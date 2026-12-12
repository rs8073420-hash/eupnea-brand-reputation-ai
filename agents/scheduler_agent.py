"""
Holistic Brand Reputation Index Calculator & Autonomous Background Monitor Loop.
Aggregates live metrics across AI Visibility, Web Listening, External Reviews, and PR Coverage,
and optionally runs periodic background sweeps.
"""

import os
import threading
import time
from typing import Any, Dict, Optional

import db_store
from agents import ai_visibility_agent, web_listener_agent, reputation_reviews_agent, pr_platforms_agent

_MONITOR_THREAD: Optional[threading.Thread] = None
_STOP_EVENT = threading.Event()


def compute_holistic_reputation_metrics() -> Dict[str, Any]:
    """Calculates unified Holistic Brand Reputation Index (0-100) from real DB telemetry."""
    db = db_store.get_db()
    try:
        probes = db.query_all("SELECT geo_score, entity_clarity_score, accelerator_accuracy_score, disambiguation_score FROM ai_visibility_probes")
        audits = db.query_all("SELECT overall_geo_score FROM technical_geo_audits")
        mentions = db.query_all("SELECT classification, sentiment, status, relevance_score FROM web_mentions")
        rev_platforms = db.query_all("SELECT profile_status, rating, review_count, accelerator_mentions, ai_citation_weight FROM review_platforms")
        reviews = db.query_all("SELECT status, rating FROM reviews_and_campaigns")
        pr_list = db.query_all("SELECT cost_tier, status, composite_score FROM pr_platforms")
        runs = db.query_all("SELECT * FROM agent_runs ORDER BY id DESC LIMIT 12")
    finally:
        db.close()

    # 1. AI Visibility & GEO Pillar
    avg_probe = sum(int(p["geo_score"] or 0) for p in probes) / max(1, len(probes))
    avg_audit = sum(int(a["overall_geo_score"] or 0) for a in audits) / max(1, len(audits))
    ai_visibility_index = int(round(0.6 * avg_probe + 0.4 * avg_audit))

    # 2. Web Listening & Engagement Pillar
    real_mentions = [m for m in mentions if m["classification"] != "Entity Collision Noise"]
    noise_mentions = [m for m in mentions if m["classification"] == "Entity Collision Noise"]
    pos_or_engaged = sum(1 for m in real_mentions if m["sentiment"] == "Positive" or m["status"] in ("Approved", "Published / Engaged"))
    risk_count = sum(1 for m in real_mentions if m["sentiment"] == "Risk / Correction Needed" and m["status"] not in ("Approved", "Published / Engaged"))
    web_health_index = int(max(15, min(95, 42 + pos_or_engaged * 6 - risk_count * 7)))

    # 3. External Review Ecosystem Pillar (Beyond Clutch)
    active_or_listed = sum(1 for rp in rev_platforms if "Active" in (rp["profile_status"] or "") or "Listed" in (rp["profile_status"] or ""))
    published_accel_reviews = sum(1 for rv in reviews if rv["status"] != "Campaign Staged")
    review_coverage_index = int(max(20, min(95, (active_or_listed / max(1, len(rev_platforms))) * 55 + min(40, published_accel_reviews * 8))))

    # 4. PR & Earned Authority Readiness Pillar
    free_count = sum(1 for p in pr_list if "Free" in (p["cost_tier"] or ""))
    pitched_or_pub = sum(1 for p in pr_list if p["status"] in ("Pitched", "Published"))
    shortlisted = sum(1 for p in pr_list if p["status"] == "Shortlisted")
    pr_authority_index = int(max(25, min(95, 38 + min(25, free_count) + min(20, shortlisted * 2) + pitched_or_pub * 6)))

    holistic_index = int(round(
        0.35 * ai_visibility_index
        + 0.25 * web_health_index
        + 0.20 * review_coverage_index
        + 0.20 * pr_authority_index
    ))

    return {
        "holistic_reputation_index": holistic_index,
        "pillars": {
            "ai_visibility": ai_visibility_index,
            "web_engagement": web_health_index,
            "review_ecosystem": review_coverage_index,
            "pr_authority": pr_authority_index,
        },
        "counts": {
            "ai_probes": len(probes),
            "site_audits": len(audits),
            "total_mentions": len(mentions),
            "real_mentions": len(real_mentions),
            "collision_noise": len(noise_mentions),
            "opportunities": sum(1 for m in real_mentions if m["classification"] == "Engagement Opportunity"),
            "drafts_ready": sum(1 for m in real_mentions if m["status"] == "Draft Ready"),
            "review_platforms": len(rev_platforms),
            "reviews_logged": len(reviews),
            "pr_platforms": len(pr_list),
            "pr_free_count": free_count,
            "pr_pitched_or_live": pitched_or_pub,
        },
        "recent_runs": runs,
        "auto_monitor_enabled": db_store.get_setting("auto_monitor_enabled", "0") == "1",
        "monitor_interval_minutes": int(db_store.get_setting("monitor_interval_minutes", "360") or 360),
    }


def run_full_autonomous_sweep(trigger_type: str = "manual") -> Dict[str, Any]:
    """Executes all 4 autonomous intelligence agents in sequence and records telemetry."""
    started = time.time()
    geo_res = ai_visibility_agent.audit_website_geo("https://eupnea.co.uk/")
    web_res = web_listener_agent.run_live_web_sweep()
    rev_res = reputation_reviews_agent.probe_review_platforms()

    # Verify top 3 unverified/oldest PR platforms without blocking long
    db = db_store.get_db()
    try:
        top_pr = db.query_all("SELECT id FROM pr_platforms ORDER BY composite_score DESC LIMIT 3")
    finally:
        db.close()
    pr_checked = 0
    for row in top_pr:
        try:
            pr_platforms_agent.verify_pr_platform_live(row["id"])
            pr_checked += 1
        except Exception:
            pass

    dur = int((time.time() - started) * 1000)
    summary = (
        f"Full Sweep ({trigger_type}): eupnea.co.uk GEO={geo_res['overall_geo_score']}/100 | "
        f"Web={web_res['new_saved']} new mentions | Reviews={rev_res['reachable']}/{rev_res['checked']} live | "
        f"PR={pr_checked} top portals verified."
    )
    db_store.log_agent_run("Master Reputation Swarm", summary, items_processed=1 + web_res["new_saved"] + rev_res["checked"], trigger_type=trigger_type, duration_ms=dur)
    return {"summary": summary, "geo": geo_res, "web": web_res, "reviews": rev_res, "pr_checked": pr_checked, "duration_ms": dur}


def start_background_monitor() -> None:
    global _MONITOR_THREAD
    if _MONITOR_THREAD and _MONITOR_THREAD.is_alive():
        return
    if os.environ.get("EUPNEA_BRAND_AUTO_MONITOR") == "1":
        db_store.set_setting("auto_monitor_enabled", "1")

    def _loop() -> None:
        while not _STOP_EVENT.is_set():
            try:
                enabled = db_store.get_setting("auto_monitor_enabled", "0") == "1"
                interval_min = max(15, int(db_store.get_setting("monitor_interval_minutes", "360") or 360))
                if enabled:
                    run_full_autonomous_sweep(trigger_type="scheduled")
            except Exception:
                interval_min = 360
            # Sleep in 15s slices so stop event stays responsive
            for _ in range(int((interval_min * 60) / 15)):
                if _STOP_EVENT.is_set():
                    return
                time.sleep(15)

    _MONITOR_THREAD = threading.Thread(target=_loop, daemon=True, name="eupnea-brand-monitor")
    _MONITOR_THREAD.start()
