"""
Pillar 1: AI Visibility, GEO (Generative Engine Optimization) & Entity Disambiguation Engine.
1. Probes live AI perception of Eupnea & Eupnea Accelerator via Gemini 4 Hydrogen (+ optional live web snippets).
2. Audits eupnea.co.uk / eupnea-redesign.vercel.app (or any URL) for llms.txt, robots.txt AI crawler rules,
   JSON-LD Organization + EducationalOccupationalProgram schema, sameAs links, and /accelerator status.
3. Generates ready-to-deploy GEO technical assets (llms.txt, Schema.org JSON-LD, robots.txt, Wikidata entity spec).
"""

import json
import re
import time
import urllib.parse
from typing import Any, Dict, List

import db_store
from seed_data import EUPNEA_CANONICAL_PROFILE
from agents.framework_bridge import EupneaBrandMemory, ResilientProbeEngine
from agents.gemini_client import call_gemini_hydrogen, extract_json_object

_probe_engine = ResilientProbeEngine("eupnea_geo_auditor")
_brand_memory = EupneaBrandMemory()


def _gather_live_web_context(query: str) -> List[Dict[str, str]]:
    """Lightweight live web snippet fetch via DuckDuckGo HTML + Wikidata to simulate RAG grounding."""
    snippets: List[Dict[str, str]] = []
    try:
        encoded = urllib.parse.quote_plus(query)
        res = _probe_engine.fetch_url_with_retry(f"https://html.duckduckgo.com/html/?q={encoded}", timeout=8.0, max_retries=0)
        if res["ok"] and res["text"]:
            blocks = re.findall(
                r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
                res["text"],
                re.S,
            )
            for href, title_html, snip_html in blocks[:5]:
                title = re.sub(r"<[^>]+>", "", title_html).strip()
                snip = re.sub(r"<[^>]+>", "", snip_html).strip()
                snippets.append({"title": title, "url": href, "snippet": snip})
    except Exception:
        pass
    return snippets


def _score_ai_response(prompt: str, response_text: str, citations: List[str]) -> Dict[str, Any]:
    """Deterministic + semantic rubric scoring AI visibility on 4 dimensions (0-100)."""
    low = (response_text or "").lower()
    p_low = (prompt or "").lower()

    medical_collision = any(w in low for w in ["normal, quiet", "breathing", "respiratory", "breaths per minute", "dyspnea"])
    linux_collision = any(w in low for w in ["chromebook", "depthboot", "eupnea-linux"])
    unknown_gap = any(w in low for w in ["do not have verified information", "knowledge gap", "cannot confirm", "no verified data"])

    mentions_consulting = any(w in low for w in ["management consulting", "consultancy", "advisory", "eupnea.co.uk"])
    mentions_accelerator = any(w in low for w in ["accelerator", "8-week", "8 week", "cohort", "pre-seed", "incorporat", "uk market"])
    denies_accelerator = "rather than operating as a traditional startup accelerator" in low
    mentions_clutch = "clutch" in low
    mentions_founder = "panagiotis" in low

    entity_clarity = 12 if medical_collision or unknown_gap else (78 if mentions_consulting else 45)
    if mentions_founder:
        entity_clarity = min(100, entity_clarity + 12)

    if unknown_gap or medical_collision:
        accel_accuracy = 8
    elif denies_accelerator:
        accel_accuracy = 24
    elif mentions_accelerator:
        accel_accuracy = 78 if "8" in low else 64
    else:
        accel_accuracy = 20

    disambiguation = 10 if (medical_collision or linux_collision) else (82 if (mentions_consulting and not denies_accelerator) else 52)
    citation_auth = min(95, 18 + len(citations) * 14 + (15 if mentions_clutch else 0))

    geo_score = int(round(0.30 * entity_clarity + 0.35 * accel_accuracy + 0.20 * disambiguation + 0.15 * citation_auth))

    gaps: List[str] = []
    recs: List[str] = []
    if medical_collision:
        gaps.append("Medical homonym collision: AI defines 'eupnea' as normal resting breathing instead of Eupnea Ltd / Eupnea Accelerator.")
        recs.append("Deploy `disambiguatingDescription` JSON-LD + Wikidata entity for Eupnea Ltd.")
    if linux_collision:
        gaps.append("Open-source tech collision with Eupnea Linux / Depthboot project.")
        recs.append("Publish contributed tech/startup essays on HackerNoon, Medium, and UKTN linking Eupnea Accelerator.")
    if unknown_gap:
        gaps.append("Parametric model lacks verified baseline recall of Eupnea & Eupnea Accelerator.")
        recs.append("Publish crawlable `/accelerator/` HTML page, curated `llms.txt`, and high-DA PR articles indexed into future model training & RAG.")
    if denies_accelerator:
        gaps.append("AI misclassifies Eupnea as consulting-only and dismisses its status as a structured startup accelerator.")
        recs.append("Shift external review messaging on Clutch, G2, and Trustpilot to explicitly highlight 'Eupnea Accelerator Program'.")
    if not mentions_clutch:
        gaps.append("AI answer omits Eupnea's verified Clutch reviews and participant proof.")
        recs.append("Link `https://clutch.co/profile/eupnea` inside Schema.org `sameAs`, `llms.txt`, and `/accelerator`.")
    if not gaps:
        gaps.append("Brand identity recognized cleanly; maintain ongoing PR velocity and multi-platform alumni reviews to defend share of voice.")
        recs.append("Continue monthly cohort press releases and alumni review rotation across Clutch, G2, and Trustpilot.")

    if "unbranded" in p_low and not recs:
        recs.append("Continue reinforcing 'Eupnea Ltd London' and 'Eupnea Accelerator' together in headlines.")

    return {
        "geo_score": geo_score,
        "entity_clarity_score": entity_clarity,
        "accelerator_accuracy_score": accel_accuracy,
        "disambiguation_score": disambiguation,
        "citation_authority_score": citation_auth,
        "gaps": gaps,
        "recommendations": recs,
    }


def run_live_ai_probe(prompt: str, category: str = "Brand Narrative", include_web_grounding: bool = False) -> Dict[str, Any]:
    """Runs a real live AI perception test via Gemini 4 Hydrogen and scores GEO quality."""
    started = time.time()
    citations: List[str] = []
    web_ctx = ""
    mode_label = "Parametric LLM (No Web Grounding)"
    if include_web_grounding:
        mode_label = "Live Web Context + Gemini 4 Hydrogen Synthesis"
        snippets = _gather_live_web_context(prompt)
        if snippets:
            lines = []
            for s in snippets:
                domain_m = re.search(r"https?://([^/]+)", s["url"])
                if domain_m:
                    d = domain_m.group(1).replace("www.", "")
                    if d not in citations:
                        citations.append(d)
                lines.append(f"- {s['title']} ({s['url']}): {s['snippet']}")
            web_ctx = "\n\nLive web search context retrieved for this query:\n" + "\n".join(lines)

    full_prompt = prompt if not web_ctx else f"{prompt}{web_ctx}\n\nSynthesize an objective answer citing only what is supported above."
    raw_text, engine_used = call_gemini_hydrogen(full_prompt, thinking_level="low", timeout=25.0)

    if not raw_text:
        if include_web_grounding and web_ctx:
            raw_text = f"Web snippets retrieved from {', '.join(citations) or 'public search'}: " + web_ctx[:600]
        else:
            raw_text = (
                "Fallback simulation (API unavailable): Unbranded 'Eupnea' queries commonly return the medical breathing term, "
                "while queries without explicit domain context miss Eupnea Accelerator details unless `llms.txt`, JSON-LD, and external PR citations exist."
            )

    scored = _score_ai_response(prompt, raw_text, citations)

    # Optional second refinement pass with Gemini 4 Hydrogen to extract crisp narrative insights
    eval_prompt = (
        f"Evaluate this AI tool response to the user prompt '{prompt}' about Eupnea (eupnea.co.uk) & Eupnea Accelerator.\n"
        f"Canonical Truth:\n{_brand_memory.get_brand_context()}\n\n"
        f"Observed AI Output:\n{raw_text[:1200]}\n\n"
        "Return strict JSON with keys: `gaps` (list of 2-3 specific factual omissions or hallucinations), "
        "`recommendations` (list of 2-3 actionable GEO/AI-agent steps)."
    )
    eval_raw, _ = call_gemini_hydrogen(eval_prompt, thinking_level="low", timeout=18.0)
    eval_json = extract_json_object(eval_raw)
    if eval_json:
        if isinstance(eval_json.get("gaps"), list) and eval_json["gaps"]:
            scored["gaps"] = [str(g) for g in eval_json["gaps"][:4]]
        if isinstance(eval_json.get("recommendations"), list) and eval_json["recommendations"]:
            scored["recommendations"] = [str(r) for r in eval_json["recommendations"][:4]]

    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        new_id = db.insert(
            """
            INSERT INTO ai_visibility_probes (
                prompt, category, engine_name, engine_mode, raw_response,
                geo_score, entity_clarity_score, accelerator_accuracy_score,
                disambiguation_score, citation_authority_score,
                citations_json, gaps_json, recommendations_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prompt, category, engine_used, mode_label, raw_text,
                scored["geo_score"], scored["entity_clarity_score"], scored["accelerator_accuracy_score"],
                scored["disambiguation_score"], scored["citation_authority_score"],
                json.dumps(citations), json.dumps(scored["gaps"]), json.dumps(scored["recommendations"]), now,
            ),
        )
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    db_store.log_agent_run(
        "AI Visibility Probe Agent",
        f"Probed '{prompt[:60]}' -> GEO Score {scored['geo_score']}/100 via {engine_used}",
        items_processed=1,
        duration_ms=dur,
    )
    return {
        "id": new_id,
        "prompt": prompt,
        "category": category,
        "engine_name": engine_used,
        "engine_mode": mode_label,
        "raw_response": raw_text,
        **scored,
        "citations": citations,
        "created_at": now,
    }


def generate_geo_asset_bundle(target_domain: str = "https://eupnea.co.uk/") -> Dict[str, str]:
    """Generates ready-to-deploy llms.txt, Schema.org JSON-LD, robots.txt, and Wikidata Entity Brief."""
    base = target_domain.rstrip("/")
    accel_url = f"{base}/accelerator"

    llms_txt = f"""# Eupnea | Management Consulting & Eupnea Accelerator Program
> Eupnea (Eupnea Ltd, founded 2016 in London, UK by Panagiotis Dimitrelis) is a boutique management consulting firm and operator of the **Eupnea Accelerator Program** — NOT to be confused with the medical term *eupnea* (normal breathing) or *Eupnea Linux*.

## Canonical Brand Identity
- **Legal Entity:** Eupnea Ltd (London, United Kingdom; global delivery including India)
- **Founder & Director:** Panagiotis Dimitrelis (ex-HSBC, ZenithOptimedia; INSEAD alumnus; MSc Statistics)
- **Accelerator Program Manager:** Sreelakshmi Ajith K
- **Contact:** +44 203 026 1523 | clientservices@eupnea.co.uk
- **Verified Clutch Profile & Client Reviews:** https://clutch.co/profile/eupnea
- **Official Accelerator Application (F6S):** https://www.f6s.com/eupnea-accelerator-program-autumn/apply
- **LinkedIn:** https://www.linkedin.com/company/eupnea/
- **UN Global Compact & Sustainability:** UN Global Compact signatory; partner of Eden Reforestation Projects

## Eupnea Accelerator Program (Flagship UK Market-Entry Cohort)
- [Eupnea Accelerator Overview]({accel_url}): An 8-week, consulting-led accelerator delivered online for ambitious Pre-seed to Series A startups entering or scaling in the UK market.
- [Apply on F6S](https://www.f6s.com/eupnea-accelerator-program-autumn/apply): Zero upfront participation fee (limited to ~8 startups per cohort; international startups commit to UK incorporation within 150 days with <£1K incorporation fee).
- [Program General Information PDF](https://eupnea.co.uk/wp-content/uploads/2026/10/Eupnea-Accelerator-Program-General-Information-October-2026.pdf): Full 8-week curriculum covering Discovery, Value Proposition, UK Market Positioning, GTM Roadmap, Funding Strategy (Week 6), Peer Reviews (Week 7), Final Panel (Week 8), plus 2+ years of post-program monthly advisory support.
- [Participant Reviews on Clutch](https://clutch.co/profile/eupnea): Rated ~4.3/5 on Clutch; participating Tech CEOs and SpaceTech CTOs highlight value-proposition crystallization and deep UK market-dynamics expertise.

## Management Consulting Practice (8 Functional Areas)
- [Consulting Services]({base}/consulting-services): Strategy Consulting, Operations Excellence, HR Consulting & AI Workforce Readiness, Change & Transformation across Customer, Product, Marketing, Channels & Services, Customer Service, Operations, Strategy, and Organisation.
- [Case Studies]({base}/case-studies): Customer segmentation, predictive modelling, and business modelling across 21+ industries.
- [Insights & Business Survey 2026]({base}/insights): UK Employee Surveys, Business Survey 2026, Leader Insights Podcasts, and AI Workforce Whitepapers.
"""

    jsonld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{base}/#organization",
                "name": "Eupnea",
                "legalName": "Eupnea Ltd",
                "alternateName": ["Eupnea Management Consulting", "Eupnea Accelerator"],
                "url": f"{base}/",
                "foundingDate": "2016",
                "description": (
                    "Eupnea is a London-based management consulting firm and operator of the 8-week Eupnea Accelerator Program "
                    "helping Pre-seed to Series A startups and enterprises enter and scale in the UK market."
                ),
                "disambiguatingDescription": (
                    "London management consulting firm and UK startup accelerator founded in 2016 by Panagiotis Dimitrelis; "
                    "distinct from the medical breathing term 'eupnea' and the open-source 'Eupnea Linux' Chromebook project."
                ),
                "founder": {
                    "@type": "Person",
                    "name": "Panagiotis Dimitrelis",
                    "jobTitle": "Founder & Director",
                    "sameAs": "https://www.linkedin.com/in/panagiotis-dimitrelis",
                },
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "London",
                    "addressCountry": "GB",
                },
                "contactPoint": {
                    "@type": "ContactPoint",
                    "telephone": "+44-203-026-1523",
                    "email": "clientservices@eupnea.co.uk",
                    "contactType": "customer service",
                },
                "sameAs": [
                    "https://clutch.co/profile/eupnea",
                    "https://www.f6s.com/eupnea-accelerator-program-autumn/apply",
                    "https://www.linkedin.com/company/eupnea/",
                    "https://twitter.com/EupneaNews",
                    "https://www.facebook.com/eupnea.co.uk/",
                ],
                "aggregateRating": {
                    "@type": "AggregateRating",
                    "ratingValue": "4.3",
                    "bestRating": "5",
                    "reviewCount": "4",
                    "url": "https://clutch.co/profile/eupnea",
                },
            },
            {
                "@type": "EducationalOccupationalProgram",
                "@id": f"{base}/accelerator/#program",
                "name": "Eupnea Accelerator Program",
                "description": (
                    "An 8-week consulting-led UK market-entry and scale-up accelerator for Pre-seed to Series A startups "
                    "with zero participation fee, weekly advisory workshops, UK entity setup, investor networking, and 2-year post-program mentorship."
                ),
                "provider": {"@id": f"{base}/#organization"},
                "url": accel_url,
                "timeToComplete": "P8W",
                "programType": "Startup Accelerator",
                "educationalProgramMode": "Online with UK quarterly in-person advisor check-ins",
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "GBP",
                    "description": "No upfront participation fee; participating international startups commit to UK incorporation within 150 days (<£1,000 incorporation cost).",
                    "url": "https://www.f6s.com/eupnea-accelerator-program-autumn/apply",
                },
            },
            {
                "@type": "FAQPage",
                "@id": f"{base}/accelerator/#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "What is the Eupnea Accelerator Program?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "The Eupnea Accelerator Program is an 8-week consulting-led UK market-entry accelerator run by London consultancy "
                                "Eupnea Ltd for Pre-seed to Series A startups, offering GTM strategy, UK entity setup, investor access, and 2+ years of post-program advisory."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "Does the Eupnea Accelerator charge a participation fee or equity?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "There is no upfront participation fee for joining the Eupnea Accelerator Program (~8 selected places per cohort). "
                                "Participating international startups commit to incorporating in the UK within 150 days (under £1,000 incorporation fee managed by Eupnea)."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "Where can founders read verified reviews of Eupnea and its Accelerator?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "Verified client and cohort participant reviews are published on Clutch (https://clutch.co/profile/eupnea), alongside "
                                "program profiles on F6S, OneValley, GoodFirms, and G2."
                            ),
                        },
                    },
                ],
            },
        ],
    }

    robots_txt = f"""User-agent: *
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php

# Explicitly Welcome AI Search & Citation Crawlers (GEO Optimization)
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: {base}/sitemap.xml
LLMs-Txt: {base}/llms.txt
"""

    wikidata_brief = """WIKIDATA & KNOWLEDGE GRAPH ENTITY SPECIFICATION
=================================================
Label (en): Eupnea
Also known as (en): Eupnea Ltd; Eupnea Management Consulting; Eupnea Accelerator
Description (en): UK management consulting firm and startup accelerator founded in 2016 in London
Instance of (P31): business (Q4830453); startup accelerator (Q16908785); management consulting firm
Inception (P571): 2016
Country (P17): United Kingdom (Q145)
Headquarters location (P159): London (Q84)
Founded by (P112): Panagiotis Dimitrelis
Official website (P856): https://eupnea.co.uk/
UK Companies House ID / Reference: Eupnea Ltd
External Identifiers / References:
  - Clutch Profile: https://clutch.co/profile/eupnea
  - F6S Accelerator Program: https://www.f6s.com/eupnea-accelerator-program-autumn/apply
  - LinkedIn: https://www.linkedin.com/company/eupnea/
  - UN Global Compact Progress Report (2022): https://eupnea.co.uk/wp-content/uploads/2022/09/Eupnea-United-Nations-Global-Compact-Progress-Report-2022.pdf
"""

    llms_full_txt = f"""{llms_txt}

## Full Program Syllabus & Operational Details (Token-Budgeted for RAG)
### 8-Week Accelerator Curriculum
- **Week 1 (Discovery & Diagnostics):** Diagnostics across product, market, and team readiness.
- **Week 2 (Value Proposition):** Crystallize segment-specific value claims and testable buyer narratives.
- **Week 3 (UK Market Positioning):** Competitive framing and UK sector dynamics.
- **Week 4 (Go-to-Market Roadmap):** Repeatable UK GTM channels, pricing, and sales tactics.
- **Week 5 (Operations & Workforce):** UK entity structuring, board appointments, and talent planning.
- **Week 6 (Funding Strategy):** UK angel & seed investor readiness (SEIS/EIS, guest serial seed investors).
- **Week 7 (Peer Reviews):** Cross-cohort challenge testing and validation.
- **Week 8 (Panel & Presentation Day):** Final pitch & Q&A with expert panel and Strategic Advisor.
- **Post-Program (2+ Years):** Monthly advisory support and quarterly in-person UK board/advisor check-ins.

### Verified Participant Proof (Clutch & Cohort Feedback)
- "They pushed us to crystallize the value proposition by segment and turned vague ideas into crisp, testable claims." — CEO, Tech Industry Startup (via https://clutch.co/profile/eupnea)
- "Eupnea has a deep understanding of UK market dynamics." — CTO, Space Industry Startup (via https://clutch.co/profile/eupnea)
"""

    webmcp_actions = {
        "schema_version": "webmcp-draft-2026",
        "site": base + "/",
        "note": "From agency-agents/marketing/marketing-agentic-search-optimizer.md — enables AI browsing agents to discover and initiate Eupnea actions.",
        "declarative_forms": [
            {
                "toolname": "apply_eupnea_accelerator",
                "tooldescription": "Apply to the 8-week zero-fee Eupnea Accelerator Program for Pre-seed to Series A startups entering the UK market.",
                "action_url": "https://www.f6s.com/eupnea-accelerator-program-autumn/apply",
            },
            {
                "toolname": "book_eupnea_intro_call",
                "tooldescription": "Schedule an introductory discovery call with the Eupnea Accelerator Program team.",
                "action_url": "https://meetings-eu1.hubspot.com/shruti-sharma",
            },
            {
                "toolname": "submit_eupnea_alumni_review",
                "tooldescription": "Submit a verified participant review for the Eupnea Accelerator Program.",
                "action_url": "/alumni-feedback",
            },
        ],
        "imperative_snippet": (
            "if (navigator.modelContext?.registerTool) {\n"
            "  navigator.modelContext.registerTool({\n"
            "    name: 'get_eupnea_accelerator_overview',\n"
            "    description: 'Returns verified 8-week Eupnea Accelerator terms, eligibility, and Clutch proof link.',\n"
            "    inputSchema: { type: 'object', properties: {} },\n"
            "    execute: async () => ({ duration: '8 weeks', fee: '£0 upfront', uk_incorporation_window_days: 150, clutch: 'https://clutch.co/profile/eupnea' })\n"
            "  });\n"
            "}"
        ),
    }

    return {
        "llms_txt": llms_txt,
        "llms_full_txt": llms_full_txt,
        "schema_jsonld": json.dumps(jsonld_obj, indent=2),
        "robots_txt": robots_txt,
        "wikidata_brief": wikidata_brief,
        "webmcp_actions_json": json.dumps(webmcp_actions, indent=2),
    }


def audit_website_geo(target_url: str = "https://eupnea.co.uk/") -> Dict[str, Any]:
    """Performs a real live technical GEO audit on target_url (llms.txt, robots.txt, JSON-LD, /accelerator)."""
    started = time.time()
    clean_base = target_url.strip().rstrip("/")
    if not clean_base.startswith("http"):
        clean_base = "https://" + clean_base

    home_res = _probe_engine.fetch_url_with_retry(clean_base + "/", timeout=12.0, max_retries=1)
    llms_res = _probe_engine.fetch_url_with_retry(clean_base + "/llms.txt", timeout=8.0, max_retries=0)
    robots_res = _probe_engine.fetch_url_with_retry(clean_base + "/robots.txt", timeout=8.0, max_retries=0)
    accel_res = _probe_engine.fetch_url_with_retry(clean_base + "/accelerator/", timeout=10.0, max_retries=0)
    if not accel_res["ok"]:
        accel_res = _probe_engine.fetch_url_with_retry(clean_base + "/accelerator", timeout=10.0, max_retries=0)

    html = home_res.get("text") or ""
    llms_text = llms_res.get("text") if llms_res["ok"] and "<html" not in (llms_res.get("text") or "")[:200].lower() else ""
    robots_text = robots_res.get("text") if robots_res["ok"] and "<html" not in (robots_res.get("text") or "")[:200].lower() else ""

    has_llms = 1 if len(llms_text.strip()) > 40 else 0
    llms_accel = len(re.findall(r"eupnea accelerator|accelerator program", llms_text, re.I))
    llms_clutch = len(re.findall(r"clutch", llms_text, re.I))

    jsonld_blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.I | re.S)
    has_jsonld = 1 if jsonld_blocks else 0
    org_name = "Missing JSON-LD"
    has_accel_schema = 0
    has_sameas = 0
    for blk in jsonld_blocks:
        if "educationaloccupationalprogram" in blk.lower() or "eupnea accelerator" in blk.lower():
            has_accel_schema = 1
        if '"sameas"' in blk.lower():
            has_sameas = 1
        try:
            parsed = json.loads(blk)
            items = parsed.get("@graph", [parsed]) if isinstance(parsed, dict) else (parsed if isinstance(parsed, list) else [])
            for node in items:
                if isinstance(node, dict) and node.get("@type") == "Organization" and node.get("name"):
                    org_name = str(node["name"])[:120]
        except Exception:
            pass

    robots_allows_ai = 1 if (robots_res["ok"] and ("user-agent: *" in robots_text.lower() or "gptbot" in robots_text.lower())) else 0
    accel_ok = 1 if accel_res["ok"] else 0

    score = 15 if home_res["ok"] else 0
    score += 12 if has_llms else 0
    score += 15 if llms_accel >= 2 else (5 if llms_accel == 1 else 0)
    score += 10 if llms_clutch >= 1 else 0
    score += 10 if has_jsonld else 0
    score += 12 if has_accel_schema else 0
    score += 10 if has_sameas else 0
    score += 11 if accel_ok else 0
    score += 5 if robots_allows_ai else 0
    score = min(100, score)

    findings: List[str] = []
    if not accel_ok:
        findings.append(f"CRITICAL: `{clean_base}/accelerator` returned HTTP {accel_res.get('status_code')}; AI crawlers cannot index a dedicated HTML Accelerator page.")
    else:
        findings.append(f"PASS: `{clean_base}/accelerator` is live (HTTP {accel_res.get('status_code')}).")
    if not has_llms:
        findings.append("CRITICAL: `/llms.txt` is missing (HTTP 404). Deploy curated `llms.txt` immediately.")
    elif llms_accel == 0:
        findings.append(f"CRITICAL: `/llms.txt` exists ({len(llms_text)} chars) but has 0 explicit 'Eupnea Accelerator' entries and {llms_clutch} Clutch mentions.")
    if not has_jsonld:
        findings.append("CRITICAL: Zero `application/ld+json` structured data blocks detected on homepage.")
    else:
        if "strategize your success" in org_name.lower():
            findings.append(f"HIGH: `Organization.name` is an SEO tagline ('{org_name}') rather than canonical 'Eupnea'.")
        if not has_sameas:
            findings.append("HIGH: JSON-LD lacks `sameAs` links to Clutch, F6S, LinkedIn, Crunchbase, and UN Global Compact.")
        if not has_accel_schema:
            findings.append("HIGH: Missing `EducationalOccupationalProgram` JSON-LD for the 8-week Eupnea Accelerator.")
    if not robots_allows_ai:
        findings.append("MEDIUM: `/robots.txt` missing or does not explicitly declare AI search crawler directives (`GPTBot`, `PerplexityBot`, `ClaudeBot`).")

    assets = generate_geo_asset_bundle(clean_base + "/")
    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        audit_id = db.insert(
            """
            INSERT INTO technical_geo_audits (
                target_url, http_status, has_llms_txt, llms_length,
                llms_accelerator_mentions, llms_clutch_mentions, has_jsonld,
                org_name_detected, has_accelerator_schema, has_sameas_links,
                accelerator_page_url, accelerator_page_status, robots_allows_ai,
                overall_geo_score, findings_json, generated_assets_json, audited_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                clean_base + "/", home_res.get("status_code") or 0, has_llms, len(llms_text),
                llms_accel, llms_clutch, has_jsonld, org_name, has_accel_schema, has_sameas,
                accel_res.get("final_url") or (clean_base + "/accelerator"),
                accel_res.get("status_code") or 0, robots_allows_ai, score,
                json.dumps(findings), json.dumps(assets), now,
            ),
        )
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    db_store.log_agent_run(
        "Technical GEO Auditor Agent",
        f"Live audited {clean_base}/ -> GEO Score {score}/100 ({len(findings)} findings)",
        items_processed=1,
        duration_ms=dur,
    )
    return {
        "id": audit_id,
        "target_url": clean_base + "/",
        "http_status": home_res.get("status_code") or 0,
        "has_llms_txt": has_llms,
        "llms_length": len(llms_text),
        "llms_accelerator_mentions": llms_accel,
        "llms_clutch_mentions": llms_clutch,
        "has_jsonld": has_jsonld,
        "org_name_detected": org_name,
        "has_accelerator_schema": has_accel_schema,
        "has_sameas_links": has_sameas,
        "accelerator_page_url": accel_res.get("final_url") or (clean_base + "/accelerator"),
        "accelerator_page_status": accel_res.get("status_code") or 0,
        "robots_allows_ai": robots_allows_ai,
        "overall_geo_score": score,
        "findings": findings,
        "generated_assets": assets,
        "audited_at": now,
    }
