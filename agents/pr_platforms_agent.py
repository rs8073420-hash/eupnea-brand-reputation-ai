"""
Pillar 4 (Future Development Built Today): Free & Affordable PR Platform Discovery,
Live Verification & AI Pitch Studio.
"""

import re
import time
import urllib.parse
from typing import Any, Dict, List, Optional

import db_store
from seed_data import _score_pr_platform
from agents.framework_bridge import EupneaBrandMemory, ResilientProbeEngine
from agents.gemini_client import call_gemini_hydrogen, extract_json_object

_probe = ResilientProbeEngine("eupnea_pr_scout")
_memory = EupneaBrandMemory()


def verify_pr_platform_live(platform_id: int) -> Dict[str, Any]:
    """Verifies live reachability, intake/editorial form presence, and refreshes score."""
    started = time.time()
    db = db_store.get_db()
    try:
        p = db.query_one("SELECT * FROM pr_platforms WHERE id = ?", (platform_id,))
        if not p:
            raise ValueError("PR platform not found")
    finally:
        db.close()

    res = _probe.fetch_url_with_retry(p["submit_url"], timeout=9.0, max_retries=1)
    sc = res.get("status_code") or 0
    txt = (res.get("text") or "").lower()
    has_form_or_contact = any(k in txt for k in ["submit", "pitch", "contact", "register", "press", "story", "author", "subscribe"])
    intake_status = (
        "Live Form / Pitch Verified"
        if (res["ok"] and has_form_or_contact)
        else ("Live Reachable" if res["ok"] else ("Protected (Manual Browser)" if sc in (403, 429) else f"HTTP {sc or 'Timeout'}"))
    )

    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        db.execute(
            "UPDATE pr_platforms SET live_http_status = ?, intake_status = ?, last_verified_at = ? WHERE id = ?",
            (sc, intake_status, now, platform_id),
        )
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    db_store.log_agent_run(
        "PR Platform Verifier",
        f"Verified {p['name']} ({p['submit_url']}) -> HTTP {sc}, {intake_status}",
        items_processed=1,
        duration_ms=dur,
    )
    return {"id": platform_id, "name": p["name"], "live_http_status": sc, "intake_status": intake_status, "last_verified_at": now}


def discover_new_pr_platforms(search_topic: str) -> Dict[str, Any]:
    """Uses live web discovery + Gemini 4 Hydrogen to identify additional free/affordable PR channels."""
    started = time.time()
    q = f"{search_topic} free PR submission OR startup press pitch UK Europe"
    encoded = urllib.parse.quote_plus(q)
    res = _probe.fetch_url_with_retry(f"https://html.duckduckgo.com/html/?q={encoded}", timeout=9.0, max_retries=0)
    raw_snippets: List[str] = []
    if res["ok"] and res["text"]:
        for href, t_html in re.findall(r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', res["text"], re.S)[:8]:
            title = re.sub(r"<[^>]+>", "", t_html).strip()
            if href.startswith("http"):
                raw_snippets.append(f"- {title}: {href}")

    prompt = (
        f"You are scouting top FREE or AFFORDABLE (<£150) PR, journalist-matching, podcast, or UK/EU startup press platforms "
        f"for Eupnea & Eupnea Accelerator on topic: '{search_topic}'.\n"
        f"Live Web Candidates Found:\n" + ("\n".join(raw_snippets) or "Use verified European/UK startup press & free PR knowledge.") + "\n\n"
        "Return strict JSON with key `platforms` containing a list of 3 distinct, real platforms (do NOT invent fake domains) with fields: "
        "`name`, `domain`, `submit_url`, `category` (one of: Journalist Pitch / HARO, UK & EU Tech Press, Contributed Thought Leadership, Podcast Guesting, Free & Affordable PR Wire), "
        "`cost_tier` (Free (£0), Freemium, or Affordable (<£150)), `pricing_notes`, `domain_authority` (int 40-99), `ai_citation_weight` (int 50-99), "
        "`accelerator_relevance` (int 60-99), `pitch_ease` (int 50-99), `notes`."
    )
    raw_llm, engine_used = call_gemini_hydrogen(prompt, thinking_level="low", timeout=22.0)
    parsed = extract_json_object(raw_llm)
    candidates = parsed.get("platforms") if (parsed and isinstance(parsed.get("platforms"), list)) else []

    db = db_store.get_db()
    try:
        existing_domains = {r["domain"].lower() for r in db.query_all("SELECT domain FROM pr_platforms")}
        added: List[Dict[str, Any]] = []
        now = db_store.utc_now_str()
        for c in candidates:
            if not isinstance(c, dict):
                continue
            dom = str(c.get("domain") or "").lower().replace("www.", "").strip()
            s_url = str(c.get("submit_url") or "").strip()
            name = str(c.get("name") or "").strip()
            if not dom or not s_url.startswith("http") or not name or dom in existing_domains:
                continue
            probe_res = _probe.fetch_url_with_retry(s_url, timeout=6.0, max_retries=0)
            sc = probe_res.get("status_code") or 0
            if sc == 0:
                continue
            existing_domains.add(dom)
            da = int(c.get("domain_authority") or 72)
            ai_w = int(c.get("ai_citation_weight") or 80)
            rel = int(c.get("accelerator_relevance") or 84)
            ease = int(c.get("pitch_ease") or 78)
            cost_tier = str(c.get("cost_tier") or "Free (£0)")
            comp = _score_pr_platform(cost_tier, da, ai_w, rel, ease)
            new_id = db.insert(
                """
                INSERT INTO pr_platforms (
                    name, domain, submit_url, category, cost_tier, pricing_notes,
                    domain_authority, ai_citation_weight, accelerator_relevance, pitch_ease,
                    composite_score, intake_status, live_http_status, status,
                    pitch_angle, generated_pitch, notes, last_verified_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name, dom, s_url, str(c.get("category") or "UK & EU Tech Press"), cost_tier,
                    str(c.get("pricing_notes") or "Free / low-cost editorial submission"), da, ai_w, rel, ease,
                    comp, "Live Verified Discovery" if probe_res["ok"] else f"HTTP {sc}", sc, "Discovered",
                    search_topic, "", str(c.get("notes") or "Discovered via live PR Scout."), now,
                ),
            )
            added.append({"id": new_id, "name": name, "domain": dom, "composite_score": comp, "http_status": sc})
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    db_store.log_agent_run(
        "PR Discovery Scout",
        f"Searched '{search_topic}' -> verified and added {len(added)} new PR platform(s) via {engine_used}.",
        items_processed=len(added),
        duration_ms=dur,
    )
    return {"added_count": len(added), "added": added, "engine": engine_used, "duration_ms": dur}


def generate_pr_pitch(platform_id: int, campaign_angle: str, format_type: str = "journalist_pitch") -> Dict[str, Any]:
    """Generates a tailored journalist pitch email, AP press release, or podcast guest pitch."""
    db = db_store.get_db()
    try:
        p = db.query_one("SELECT * FROM pr_platforms WHERE id = ?", (platform_id,))
        if not p:
            raise ValueError("PR platform not found")
    finally:
        db.close()

    mode_desc = {
        "journalist_pitch": "a crisp, high-response 150-word journalist email pitch with Subject Line + 3 bullet data hooks + Panagiotis Dimitrelis bio",
        "press_release": "a publication-ready 350-word AP-style Press Release (Headline, Dateline London UK, Lead, Quote from Panagiotis Dimitrelis, About Eupnea & Eupnea Accelerator boilerplate)",
        "podcast_pitch": "a personalized 160-word Podcast Guest Pitch positioning Panagiotis Dimitrelis with 3 compelling episode topic ideas",
    }.get(format_type, "a crisp journalist email pitch")

    prompt = (
        f"Write {mode_desc} tailored specifically for **{p['name']}** ({p['domain']}, Category: {p['category']}, Cost: {p['cost_tier']}).\n"
        f"Campaign Angle: {campaign_angle}\n"
        f"Canonical Eupnea Facts:\n{_memory.get_brand_context()}\n\n"
        "REQUIREMENT: Explicitly pair 'Eupnea' with 'Eupnea Accelerator Program' and reference Clutch reviews (https://clutch.co/profile/eupnea) "
        "or F6S intake where natural so any published coverage strengthens AI search attribution.\n"
        "Return strict JSON with keys: `subject_or_headline`, `full_draft`."
    )
    raw, engine_used = call_gemini_hydrogen(prompt, thinking_level="low", timeout=25.0)
    parsed = extract_json_object(raw)

    if parsed and parsed.get("full_draft"):
        headline = str(parsed.get("subject_or_headline") or f"Eupnea Accelerator — {campaign_angle}")
        draft = f"HEADLINE / SUBJECT: {headline}\n\n{parsed['full_draft']}"
    else:
        draft = (
            f"HEADLINE / SUBJECT: How International Startups Are Entering the UK Market in 8 Weeks — Eupnea Accelerator Insights\n\n"
            f"Hi {p['name']} Editorial Team,\n\n"
            f"Regarding '{campaign_angle}': London-based management consultancy Eupnea (founded 2016 by former HSBC & ZenithOptimedia "
            f"analytics leader Panagiotis Dimitrelis) is seeing strong demand from Pre-seed to Series A founders seeking structured UK market entry "
            f"without upfront accelerator fees.\n\n"
            f"Key takeaways from the 8-week Eupnea Accelerator Program:\n"
            f"• Zero participation fee (~8 cohort startups), pairing 1-on-1 C-suite Strategic Advisors with UK GTM & entity incorporation.\n"
            f"• Direct UK angel/investor readiness + 2+ years of post-program advisory.\n"
            f"• Verified client feedback on Clutch (https://clutch.co/profile/eupnea) & application intake via F6S.\n\n"
            f"Happy to share fresh findings from Eupnea's Business Survey 2026 or arrange a quick comment from Panagiotis Dimitrelis.\n\n"
            f"Best regards,\nEupnea Program & Communications Team\nclientservices@eupnea.co.uk | +44 203 026 1523 | https://eupnea.co.uk/"
        )

    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        db.execute(
            "UPDATE pr_platforms SET pitch_angle = ?, generated_pitch = ?, status = ?, last_verified_at = ? WHERE id = ?",
            (campaign_angle, draft, "Shortlisted" if p["status"] == "Discovered" else p["status"], now, platform_id),
        )
        db.commit()
    finally:
        db.close()

    db_store.log_agent_run(
        "PR Pitch Studio Agent",
        f"Drafted {format_type} for {p['name']} on angle '{campaign_angle[:50]}' via {engine_used}.",
        items_processed=1,
    )
    return {"id": platform_id, "platform_name": p["name"], "generated_pitch": draft, "engine": engine_used}
