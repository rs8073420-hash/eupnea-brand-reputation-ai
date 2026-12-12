"""
Pillar 2: Autonomous Web Listening, Entity Disambiguation & Engagement Swarm.
Sweeps real public web feeds (Google News RSS, Bing News RSS, Hacker News Algolia,
Wikipedia/Wikidata, DuckDuckGo, and Eupnea ecosystem pages), filters out homonym collisions
(medical 'eupnea' & 'Eupnea Linux'), surfaces brand discussions & founder engagement opportunities,
and drafts Human-in-the-Loop value-first replies via Gemini 4 Hydrogen + Mem0.
"""

import html
import json
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional

from defusedxml import ElementTree as ET

import db_store
from agents.framework_bridge import EupneaBrandMemory, ResilientProbeEngine
from agents.gemini_client import call_gemini_hydrogen, extract_json_object

_probe = ResilientProbeEngine("eupnea_web_listener")
_memory = EupneaBrandMemory()


def _classify_mention(title: str, snippet: str, url: str, query: str) -> Dict[str, Any]:
    """Deterministic + contextual Entity Disambiguation & Sentiment classification."""
    text = f"{title} {snippet} {url}".lower()
    is_linux_collision = any(w in text for w in ["chromebook", "depthboot", "eupnea-linux", "hyperpnea-linux", "chromeos", "distro", "linux"])
    is_music_collision = any(w in text for w in ["pure reason revolution", "album", "prog rock", "angry metal", "distorted sound", "reunion album", "tracklist", "bandcamp"])
    is_medical_collision = any(w in text for w in [
        "respiratory", "normal breathing", "tachypnea", "dyspnea", "alveolar", "medical term",
        "physiology", "hydrogen sulfide", "rats", "in situ", "arterially", "lung", "ventilation", "apnea", "hypoxia"
    ])
    is_brand = any(w in text for w in [
        "eupnea.co.uk", "panagiotis", "dimitrelis", "clutch.co/profile/eupnea", "eupnea ltd",
        "eupnea consulting", "management consulting", "f6s.com/eupnea", "eupnea private limited"
    ])
    is_accel = any(w in text for w in ["eupnea accelerator", "8-week", "onevalley", "roundfunded", "insightex", "incubatorlist"])
    is_opportunity_q = any(w in query.lower() for w in ["uk market entry", "no equity", "zero fee", "incorporate"])

    if is_linux_collision or is_music_collision or (is_medical_collision and not is_brand):
        collision_kind = "music album ('Pure Reason Revolution - Eupnea')" if is_music_collision else (
            "Eupnea Linux OS" if is_linux_collision else "medical/biological 'eupnea'"
        )
        return {
            "classification": "Entity Collision Noise",
            "sentiment": "Neutral",
            "relevance_score": 20,
            "engagement_priority": "Low",
            "status": "Noise Archived",
            "rationale": f"Automated Entity Disambiguation filtered out non-brand homonym ({collision_kind}).",
        }

    if is_accel:
        return {
            "classification": "Accelerator Discussion",
            "sentiment": "Positive" if not any(n in text for n in ["sparse", "non-existent", "scam", "issue"]) else "Risk / Correction Needed",
            "relevance_score": 92,
            "engagement_priority": "High",
            "status": "New",
            "rationale": "Direct external coverage or listing referencing Eupnea Accelerator Program.",
        }

    if is_brand:
        sentiment = "Risk / Correction Needed" if any(n in text for n in ["404", "missing", "complaint", "bad"]) else "Positive"
        return {
            "classification": "Brand Mention",
            "sentiment": sentiment,
            "relevance_score": 90,
            "engagement_priority": "High",
            "status": "New",
            "rationale": "Verified brand mention tied to Eupnea Ltd, Panagiotis Dimitrelis, or eupnea.co.uk.",
        }

    if is_opportunity_q or any(w in text for w in ["uk startup", "market entry", "incorporate in the uk", "uk accelerator", "founder"]):
        return {
            "classification": "Engagement Opportunity",
            "sentiment": "Neutral",
            "relevance_score": 84,
            "engagement_priority": "High",
            "status": "New",
            "rationale": "Active founder or ecosystem conversation about UK market entry / startup acceleration where Eupnea can offer helpful insight.",
        }

    if "eupnea" in text:
        return {
            "classification": "Entity Collision Noise",
            "sentiment": "Neutral",
            "relevance_score": 25,
            "engagement_priority": "Low",
            "status": "Noise Archived",
            "rationale": "Unverified 'Eupnea' reference lacking UK business, consulting, or accelerator context — isolated as homonym noise.",
        }

    return {
        "classification": "Engagement Opportunity",
        "sentiment": "Neutral",
        "relevance_score": 65,
        "engagement_priority": "Medium",
        "status": "New",
        "rationale": "General web discussion matching monitored watchlist query.",
    }


def _scan_google_news_rss(query: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    q_enc = urllib.parse.quote_plus(query)
    url = f"https://news.google.com/rss/search?q={q_enc}&hl=en-GB&gl=GB&ceid=GB:en"
    res = _probe.fetch_url_with_retry(url, timeout=8.0, max_retries=0)
    if not res["ok"] or not res["text"]:
        return items
    try:
        root = ET.fromstring(res["text"])
        for it in root.findall(".//item")[:6]:
            title = html.unescape(it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            pub = (it.findtext("pubDate") or "")[:25]
            desc = re.sub(r"<[^>]+>", "", html.unescape(it.findtext("description") or "")).strip()[:280]
            if title and link:
                items.append({
                    "source_platform": "Google News",
                    "channel_type": "News & Press",
                    "title": title[:180],
                    "url": link,
                    "snippet": desc or f"Google News indexed article matching {query}",
                    "author": "News Publisher",
                    "published_at": pub or db_store.utc_now_str()[:10],
                    "query_matched": query,
                })
    except Exception:
        pass
    return items


def _scan_bing_news_rss(query: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    q_enc = urllib.parse.quote_plus(query)
    url = f"https://www.bing.com/news/search?q={q_enc}&format=rss"
    res = _probe.fetch_url_with_retry(url, timeout=8.0, max_retries=0)
    if not res["ok"] or not res["text"]:
        return items
    try:
        root = ET.fromstring(res["text"])
        for it in root.findall(".//item")[:6]:
            title = html.unescape(it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            pub = (it.findtext("pubDate") or "")[:25]
            desc = re.sub(r"<[^>]+>", "", html.unescape(it.findtext("description") or "")).strip()[:280]
            if title and link:
                items.append({
                    "source_platform": "Bing News",
                    "channel_type": "News & Press",
                    "title": title[:180],
                    "url": link,
                    "snippet": desc or f"Bing News match for {query}",
                    "author": "News Publisher",
                    "published_at": pub or db_store.utc_now_str()[:10],
                    "query_matched": query,
                })
    except Exception:
        pass
    return items


def _scan_hacker_news(query: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    clean_q = query.replace('"', "")
    q_enc = urllib.parse.quote_plus(clean_q)
    url = f"https://hn.algolia.com/api/v1/search?query={q_enc}&hitsPerPage=6"
    res = _probe.fetch_url_with_retry(url, timeout=8.0, max_retries=0)
    if not res["ok"] or not res["text"]:
        return items
    try:
        hits = json.loads(res["text"]).get("hits", [])
        for h in hits[:5]:
            title = (h.get("title") or h.get("story_title") or "").strip()
            link = h.get("url") or h.get("story_url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
            if title:
                items.append({
                    "source_platform": "Hacker News",
                    "channel_type": "Tech Forum",
                    "title": title[:180],
                    "url": link,
                    "snippet": (h.get("comment_text") or f"HN discussion ({h.get('num_comments', 0)} comments, {h.get('points', 0)} pts)").replace("<p>", " ")[:260],
                    "author": h.get("author") or "HN User",
                    "published_at": (h.get("created_at") or "")[:10] or db_store.utc_now_str()[:10],
                    "query_matched": clean_q,
                })
    except Exception:
        pass
    return items


def _scan_duckduckgo_web(query: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    q_enc = urllib.parse.quote_plus(query)
    res = _probe.fetch_url_with_retry(f"https://html.duckduckgo.com/html/?q={q_enc}", timeout=9.0, max_retries=0)
    if not res["ok"] or not res["text"]:
        return items
    blocks = re.findall(
        r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
        res["text"],
        re.S,
    )
    for href, t_html, s_html in blocks[:6]:
        title = html.unescape(re.sub(r"<[^>]+>", "", t_html)).strip()
        snip = html.unescape(re.sub(r"<[^>]+>", "", s_html)).strip()
        domain_m = re.search(r"https?://([^/]+)", href)
        src = domain_m.group(1).replace("www.", "") if domain_m else "Open Web"
        ch_type = "Founder Discussion" if any(k in src for k in ["reddit", "quora", "indiehackers", "linkedin"]) else (
            "Review Platform" if any(k in src for k in ["clutch", "g2", "trustpilot", "goodfirms", "f6s"]) else "Open Web"
        )
        if title and href.startswith("http"):
            items.append({
                "source_platform": src,
                "channel_type": ch_type,
                "title": title[:180],
                "url": href,
                "snippet": snip[:300],
                "author": src,
                "published_at": db_store.utc_now_str()[:10],
                "query_matched": query,
            })
    return items


def _scan_wikipedia_wikidata(query: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    clean_q = re.sub(r'["()]', "", query).split(" OR ")[0].strip()
    if not clean_q:
        return items
    q_enc = urllib.parse.quote_plus(clean_q)
    res = _probe.fetch_url_with_retry(
        f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q_enc}&format=json&srlimit=3",
        timeout=7.0,
        max_retries=0,
    )
    if res["ok"] and res["text"]:
        try:
            for hit in json.loads(res["text"]).get("query", {}).get("search", [])[:3]:
                title = hit.get("title", "")
                snip = re.sub(r"<[^>]+>", "", hit.get("snippet", "")).strip()
                items.append({
                    "source_platform": "Wikipedia",
                    "channel_type": "Knowledge Graph",
                    "title": f"Wikipedia Entry: {title}",
                    "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                    "snippet": snip or "Wikipedia Knowledge Graph entity check.",
                    "author": "Wikipedia",
                    "published_at": (hit.get("timestamp") or "")[:10] or db_store.utc_now_str()[:10],
                    "query_matched": clean_q,
                })
        except Exception:
            pass
    return items


def run_live_web_sweep(custom_keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    """Sweeps all active watchlist queries across Google News, Bing News, Hacker News, Wikipedia, and Web Search."""
    started = time.time()
    db = db_store.get_db()
    try:
        if custom_keywords:
            queries = [{"id": None, "keyword": k} for k in custom_keywords if k.strip()]
        else:
            rules = db.query_all("SELECT id, keyword FROM watchlist_rules WHERE active = 1 ORDER BY id ASC")
            queries = rules or [{"id": None, "keyword": '"Eupnea Accelerator"'}]
        existing_urls = {r["url"] for r in db.query_all("SELECT url FROM web_mentions")}
        existing_titles = {r["title"].lower() for r in db.query_all("SELECT title FROM web_mentions")}
    finally:
        db.close()

    collected: List[Dict[str, Any]] = []
    tasks = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for q_obj in queries[:6]:
            kw = q_obj["keyword"]
            tasks.append(pool.submit(_scan_google_news_rss, kw))
            tasks.append(pool.submit(_scan_bing_news_rss, kw))
            tasks.append(pool.submit(_scan_hacker_news, kw))
            tasks.append(pool.submit(_scan_duckduckgo_web, kw))
            tasks.append(pool.submit(_scan_wikipedia_wikidata, kw))
        for fut in as_completed(tasks):
            try:
                collected.extend(fut.result() or [])
            except Exception:
                pass

    inserted = 0
    brand_hits = 0
    opportunity_hits = 0
    noise_filtered = 0
    now = db_store.utc_now_str()

    db = db_store.get_db()
    try:
        for item in collected:
            url = item["url"].strip()
            t_low = item["title"].lower().strip()
            if not url or url in existing_urls or t_low in existing_titles:
                continue
            existing_urls.add(url)
            existing_titles.add(t_low)

            meta = _classify_mention(item["title"], item["snippet"], url, item["query_matched"])
            if meta["classification"] == "Entity Collision Noise":
                noise_filtered += 1
            elif meta["classification"] == "Engagement Opportunity":
                opportunity_hits += 1
            else:
                brand_hits += 1

            db.insert(
                """
                INSERT INTO web_mentions (
                    source_platform, channel_type, title, url, snippet, author,
                    published_at, query_matched, classification, sentiment,
                    relevance_score, engagement_priority, status, draft_reply,
                    ai_rationale, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["source_platform"], item["channel_type"], item["title"], url,
                    item["snippet"], item["author"], item["published_at"], item["query_matched"],
                    meta["classification"], meta["sentiment"], meta["relevance_score"],
                    meta["engagement_priority"], meta["status"], "", meta["rationale"], now,
                ),
            )
            inserted += 1

        for q_obj in queries:
            if q_obj.get("id"):
                db.execute("UPDATE watchlist_rules SET last_checked_at = ? WHERE id = ?", (now, q_obj["id"]))
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    summary = (
        f"Web sweep checked {len(queries)} watchlist queries: {len(collected)} raw results, "
        f"{inserted} new unique items saved ({brand_hits} brand/accel, {opportunity_hits} opportunities, {noise_filtered} noise filtered)."
    )
    db_store.log_agent_run("Web Listening Swarm", summary, items_processed=inserted, duration_ms=dur)
    return {
        "queries_checked": len(queries),
        "raw_collected": len(collected),
        "new_saved": inserted,
        "brand_hits": brand_hits,
        "opportunity_hits": opportunity_hits,
        "noise_filtered": noise_filtered,
        "duration_ms": dur,
        "summary": summary,
    }


def draft_engagement_reply(mention_id: int, tone: str = "Consultative & Value-First") -> Dict[str, Any]:
    """Generates a non-spammy, value-first engagement response using Gemini 4 Hydrogen + Mem0."""
    db = db_store.get_db()
    try:
        m = db.query_one("SELECT * FROM web_mentions WHERE id = ?", (mention_id,))
        if not m:
            raise ValueError("Mention not found")
    finally:
        db.close()

    prompt = (
        f"You are Eupnea's Brand & Accelerator Engagement Advisor.\n"
        f"Brand Facts:\n{_memory.get_brand_context()}\n\n"
        f"Target Web Discussion:\n"
        f"- Source: {m['source_platform']} ({m['channel_type']})\n"
        f"- Classification: {m['classification']} | Sentiment: {m['sentiment']}\n"
        f"- Title: {m['title']}\n"
        f"- Context: {m['snippet']}\n"
        f"- URL: {m['url']}\n\n"
        f"Write a concise, genuine, non-salesy public response (90-140 words) in tone '{tone}'. "
        "If it is a founder discussion/opportunity, give 2 concrete UK market-entry insights first and naturally mention "
        "Eupnea's 8-week zero-fee Accelerator (https://eupnea.co.uk/). If it is a review or news mention, reinforce "
        "Eupnea Accelerator's UK expansion focus and link https://clutch.co/profile/eupnea where natural. "
        "Return strict JSON with keys: `reply_text`, `rationale`."
    )
    raw, engine_used = call_gemini_hydrogen(prompt, thinking_level="low", timeout=22.0)
    parsed = extract_json_object(raw)

    if parsed and parsed.get("reply_text"):
        reply_text = str(parsed["reply_text"]).strip()
        rationale = str(parsed.get("rationale") or f"Drafted by {engine_used}").strip()
    else:
        if m["classification"] == "Engagement Opportunity":
            reply_text = (
                "When entering the UK market as an international startup, two early moves prevent costly delays: "
                "(1) validating UK buyer positioning and pricing before scaling outreach, and (2) planning UK entity "
                "incorporation early so UK enterprise buyers and SEIS/EIS investors engage smoothly. At Eupnea in London, "
                "our 8-week consulting-led Accelerator helps Pre-seed to Series A founders navigate UK GTM, entity setup, "
                "and investor readiness with zero upfront participation fee — happy to share our overview pack if helpful."
            )
        else:
            reply_text = (
                "Thank you for highlighting Eupnea! Founded in London in 2016, we combine management consulting across "
                "strategy, operations, and AI workforce readiness with the 8-week Eupnea Accelerator Program for startups "
                "expanding into the UK. Founders can explore participant reviews on Clutch (https://clutch.co/profile/eupnea) "
                "or apply via F6S."
            )
        rationale = f"Structured brand-anchored response ({engine_used})"

    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        db.execute(
            "UPDATE web_mentions SET draft_reply = ?, ai_rationale = ?, status = ?, updated_at = ? WHERE id = ?",
            (reply_text, rationale, "Draft Ready", now, mention_id),
        )
        db.commit()
    finally:
        db.close()

    return {"id": mention_id, "draft_reply": reply_text, "ai_rationale": rationale, "status": "Draft Ready", "engine": engine_used}
