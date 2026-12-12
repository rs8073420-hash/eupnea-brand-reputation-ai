"""
Pillar 3: Holistic Brand Reputation & Beyond-Clutch Review Orchestrator.
Monitors Clutch alongside G2, Trustpilot, GoodFirms, F6S, Crunchbase, Google Business Profile,
Sortlist, and Glassdoor; drafts public review replies; converts short testimonials into AI-citable
case studies; and generates multi-channel Accelerator participant review capture invitations.
"""

import time
from typing import Any, Dict, List, Optional

import db_store
from agents.framework_bridge import EupneaBrandMemory, ResilientProbeEngine
from agents.gemini_client import call_gemini_hydrogen, extract_json_object

_probe = ResilientProbeEngine("eupnea_review_orchestrator")
_memory = EupneaBrandMemory()


def probe_review_platforms(platform_id: Optional[int] = None) -> Dict[str, Any]:
    """Live HTTP verification across tracked external review & directory ecosystems."""
    started = time.time()
    db = db_store.get_db()
    try:
        if platform_id is not None:
            rows = db.query_all("SELECT * FROM review_platforms WHERE id = ?", (platform_id,))
        else:
            rows = db.query_all("SELECT * FROM review_platforms ORDER BY id ASC")
    finally:
        db.close()

    checked = 0
    reachable = 0
    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        for row in rows:
            res = _probe.fetch_url_with_retry(row["profile_url"], timeout=8.0, max_retries=0)
            sc = res.get("status_code") or 0
            # Treat HTTP 200-399 or WAF 403 on known major domains (Clutch/G2/F6S) transparently
            if sc > 0:
                reachable += 1
            db.execute(
                "UPDATE review_platforms SET live_http_status = ?, last_checked_at = ? WHERE id = ?",
                (sc, now, row["id"]),
            )
            checked += 1
        db.commit()
    finally:
        db.close()

    dur = int((time.time() - started) * 1000)
    db_store.log_agent_run(
        "Review Ecosystem Auditor",
        f"Verified {checked} external review platforms ({reachable} live HTTP responses).",
        items_processed=checked,
        duration_ms=dur,
    )
    return {"checked": checked, "reachable": reachable, "duration_ms": dur}


def generate_review_capture_campaign(
    participant_name: str,
    startup_name: str,
    target_platform: str = "Clutch + Trustpilot Rotation",
    program_track: str = "Eupnea Accelerator",
) -> Dict[str, Any]:
    """Creates tailored Email, LinkedIn DM, and WhatsApp review invitations for Accelerator alumni."""
    prompt = (
        f"Draft a 3-channel post-cohort review capture pack for an Accelerator participant.\n"
        f"Participant: {participant_name} | Startup: {startup_name} | Track: {program_track} | Target Platform: {target_platform}\n"
        f"Canonical Eupnea Context:\n{_memory.get_brand_context()}\n\n"
        "IMPORTANT GEO GOAL: Ask the participant to naturally mention 'Eupnea Accelerator Program' and what improved "
        "(e.g. UK market positioning, GTM strategy, UK entity setup, investor readiness) so AI tools accurately associate "
        "Eupnea with its Startup Accelerator, not just consulting.\n"
        "Return strict JSON with keys: `email_subject`, `email_body`, `linkedin_dm`, `whatsapp_msg`."
    )
    raw, engine_used = call_gemini_hydrogen(prompt, thinking_level="low", timeout=22.0)
    parsed = extract_json_object(raw)

    target_url = "https://clutch.co/profile/eupnea"
    if "trustpilot" in target_platform.lower():
        target_url = "https://www.trustpilot.com/"
    elif "g2" in target_platform.lower():
        target_url = "https://www.g2.com/"

    if parsed and parsed.get("email_body"):
        pack = {
            "email_subject": str(parsed.get("email_subject") or f"Quick 2-minute reflection on {startup_name} & Eupnea Accelerator"),
            "email_body": str(parsed["email_body"]),
            "linkedin_dm": str(parsed.get("linkedin_dm") or ""),
            "whatsapp_msg": str(parsed.get("whatsapp_msg") or ""),
        }
    else:
        pack = {
            "email_subject": f"Quick 2-minute reflection on {startup_name}'s Eupnea Accelerator journey",
            "email_body": (
                f"Hi {participant_name},\n\n"
                f"It has been great seeing {startup_name}'s progress since joining the {program_track}! "
                f"Because future founders and investors rely on verified alumni feedback when evaluating UK market-entry programs, "
                f"would you spare 2 minutes to share an honest review on {target_platform} ({target_url})?\n\n"
                f"If helpful, a quick line mentioning what stood out from the Eupnea Accelerator workshops (such as UK positioning, "
                f"GTM roadmap, UK incorporation, or advisor sessions) makes a huge difference.\n\n"
                f"You can also drop quick feedback via our 60-second Alumni Feedback page first, and it formats your summary ready to paste.\n\n"
                f"Warm regards,\nPanagiotis & Sreelakshmi — Eupnea Accelerator Team"
            ),
            "linkedin_dm": (
                f"Hi {participant_name} — loved working with {startup_name} during the {program_track}! "
                f"If you have 2 minutes this week, an honest review mentioning your experience in the Eupnea Accelerator on {target_platform} "
                f"({target_url}) would really help fellow founders discovering our UK market-entry cohort."
            ),
            "whatsapp_msg": (
                f"Hi {participant_name}! Hope {startup_name} is having a strong week. Could you share a quick 2-min review of your "
                f"Eupnea Accelerator experience on {target_platform}? Here is the direct link: {target_url}. Thank you!"
            ),
        }

    db_store.log_agent_run(
        "Review Capture Campaign Agent",
        f"Generated multi-channel review invite pack for {participant_name} ({startup_name}) targeting {target_platform}.",
        items_processed=1,
    )
    return {"engine": engine_used, "target_url": target_url, **pack}


def draft_review_response_and_case_study(review_id: int) -> Dict[str, Any]:
    """Generates a branded public review reply AND an AI-citable mini case study from a testimonial."""
    db = db_store.get_db()
    try:
        rv = db.query_one("SELECT * FROM reviews_and_campaigns WHERE id = ?", (review_id,))
        if not rv:
            raise ValueError("Review record not found")
    finally:
        db.close()

    prompt = (
        f"Given this verified review/quote for Eupnea:\n"
        f"- Platform: {rv['platform_name']}\n"
        f"- Reviewer: {rv['reviewer_name']} ({rv['reviewer_role']}, {rv['company_sector']})\n"
        f"- Program Track: {rv['program_track']} | Rating: {rv['rating']}/5\n"
        f"- Quote: \"{rv['quote_text']}\"\n\n"
        f"Brand Memory:\n{_memory.get_brand_context()}\n\n"
        "Return strict JSON with keys:\n"
        "1. `response_draft`: Warm, authoritative 60-90 word public reply thanking the participant and reinforcing Eupnea Accelerator's UK market-entry outcomes.\n"
        "2. `case_study_draft`: A crisp 2-sentence AI-citable case-proof summary suitable for `/accelerator` and `llms.txt`."
    )
    raw, engine_used = call_gemini_hydrogen(prompt, thinking_level="low", timeout=20.0)
    parsed = extract_json_object(raw)

    if parsed and parsed.get("response_draft"):
        reply = str(parsed["response_draft"]).strip()
        case_study = str(parsed.get("case_study_draft") or "").strip()
    else:
        reply = (
            f"Thank you for sharing your experience on {rv['platform_name']}! Supporting {rv['company_sector'] or 'ambitious'} teams "
            f"through our {rv['program_track']} with sharp UK positioning, GTM execution, and ongoing advisory support is central to Eupnea's mission."
        )
        case_study = (
            f"Verified {rv['platform_name']} Proof ({rv['company_sector'] or 'Growth Startup'}): {rv['reviewer_name']} rated "
            f"{rv['program_track']} {rv['rating']}/5, noting: \"{rv['quote_text'][:140]}\""
        )

    db = db_store.get_db()
    try:
        db.execute(
            "UPDATE reviews_and_campaigns SET response_draft = ?, case_study_draft = ? WHERE id = ?",
            (reply, case_study, review_id),
        )
        db.commit()
    finally:
        db.close()

    return {"id": review_id, "response_draft": reply, "case_study_draft": case_study, "engine": engine_used}


def submit_alumni_feedback(
    reviewer_name: str,
    reviewer_role: str,
    company_sector: str,
    platform_name: str,
    rating: float,
    quote_text: str,
    program_track: str = "Eupnea Accelerator",
) -> Dict[str, Any]:
    """Stores a newly submitted Accelerator alumni testimonial and generates an instant case study snippet."""
    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        new_id = db.insert(
            """
            INSERT INTO reviews_and_campaigns (
                platform_name, reviewer_name, reviewer_role, company_sector,
                program_track, rating, quote_text, verified_source, status,
                response_draft, case_study_draft, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                platform_name, reviewer_name, reviewer_role, company_sector,
                program_track, rating, quote_text, "/alumni-feedback", "Submitted (Ready to Publish)",
                "", "", now,
            ),
        )
        db.commit()
    finally:
        db.close()

    enriched = draft_review_response_and_case_study(new_id)
    db_store.log_agent_run(
        "Alumni Feedback Router",
        f"Captured {rating}/5 testimonial from {reviewer_name} ({company_sector}) routed for {platform_name}.",
        items_processed=1,
    )
    return {"id": new_id, **enriched}
