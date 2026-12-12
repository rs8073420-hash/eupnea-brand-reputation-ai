"""
Eupnea Brand, AI Visibility & Holistic Reputation Intelligence Platform (Project 6)
FastAPI Server exposing:
1. AI Visibility & GEO Lab (Live Gemini 4 Hydrogen Probe, Site GEO Audit, llms.txt / JSON-LD / robots.txt Generator)
2. Autonomous Web Listening & Engagement Swarm (Live Google/Bing News, Hacker News, DuckDuckGo + Entity Disambiguation)
3. Holistic Reviews & Beyond-Clutch Orchestration (+ /alumni-feedback public intake router)
4. Free & Affordable PR Platform Discovery, Live Verification & AI Pitch Studio
"""

import csv
import io
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Path as ApiPath, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

import db_store
import seed_data
from agents import (
    ai_visibility_agent,
    fleet_50_orchestrator,
    framework_bridge,
    gemini_client,
    langgraph_trainer_optimizer,
    pr_platforms_agent,
    reputation_reviews_agent,
    scheduler_agent,
    web_listener_agent,
)

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(
    title="Eupnea Brand, AI Visibility & Reputation Intelligence Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_no_cache_api_headers(request: Request, call_next):
    resp = await call_next(request)
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        resp.headers["Pragma"] = "no-cache"
    return resp


def _bootstrap() -> None:
    db_store.init_schema()
    seed_data.seed_verified_baseline()
    fleet_50_orchestrator.ensure_50_agents_seeded()


@app.on_event("startup")
def on_startup() -> None:
    _bootstrap()
    scheduler_agent.start_background_monitor()
    fleet_50_orchestrator.start_50_agent_background_orchestrator()


_bootstrap()


# --- Pydantic Request Schemas ---
class ProbeRequest(BaseModel):
    prompt: str = Field(..., min_length=3)
    category: str = "Brand Narrative"
    include_web_grounding: bool = False


class AuditRequest(BaseModel):
    target_url: str = "https://eupnea.co.uk/"


class MonitorSettingsRequest(BaseModel):
    auto_monitor_enabled: bool
    monitor_interval_minutes: int = Field(default=360, ge=15, le=10080)


class WebSweepRequest(BaseModel):
    custom_keywords: Optional[List[str]] = None


class DraftReplyRequest(BaseModel):
    tone: str = "Consultative & Value-First"


class MentionUpdateRequest(BaseModel):
    status: Optional[str] = None
    draft_reply: Optional[str] = None
    engagement_priority: Optional[str] = None


class WatchlistCreateRequest(BaseModel):
    keyword: str = Field(..., min_length=2)
    category: str = "Brand"
    source_scope: str = "All Web Channels"
    check_interval_hours: int = Field(default=6, ge=1, le=168)


class ReviewCampaignRequest(BaseModel):
    participant_name: str = Field(..., min_length=2)
    startup_name: str = Field(..., min_length=2)
    target_platform: str = "Clutch + Trustpilot Rotation"
    program_track: str = "Eupnea Accelerator"


class AlumniFeedbackRequest(BaseModel):
    reviewer_name: str = Field(..., min_length=2)
    reviewer_role: str = "Founder / CEO"
    company_sector: str = "B2B SaaS / Technology"
    platform_name: str = "Clutch.co"
    rating: float = Field(default=5.0, ge=1.0, le=5.0)
    quote_text: str = Field(..., min_length=12)
    program_track: str = "Eupnea Accelerator"


class AddReviewPlatformRequest(BaseModel):
    platform_name: str = Field(..., min_length=2)
    domain: str = Field(..., min_length=3)
    profile_url: str = Field(..., min_length=8)
    category: str = "B2B & Accelerator"
    priority_tier: str = "High"
    notes: str = ""


class DiscoverPrRequest(BaseModel):
    search_topic: str = Field(default="UK startup accelerator market entry", min_length=3)


class AddPrPlatformRequest(BaseModel):
    name: str = Field(..., min_length=2)
    domain: str = Field(..., min_length=3)
    submit_url: str = Field(..., min_length=8)
    category: str = "UK & EU Tech Press"
    cost_tier: str = "Free (£0)"
    pricing_notes: str = "Free editorial / community pitch"
    domain_authority: int = Field(default=75, ge=1, le=100)
    ai_citation_weight: int = Field(default=85, ge=1, le=100)
    accelerator_relevance: int = Field(default=88, ge=1, le=100)
    pitch_ease: int = Field(default=80, ge=1, le=100)
    notes: str = ""


class GeneratePitchRequest(BaseModel):
    campaign_angle: str = Field(default="Eupnea Accelerator 8-Week UK Market-Entry Program & Business Survey 2026", min_length=5)
    format_type: str = "journalist_pitch"


class PrUpdateRequest(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    generated_pitch: Optional[str] = None


class FleetRunRequest(BaseModel):
    division: str = "all"


class TrainOptimizeRequest(BaseModel):
    max_iterations: int = Field(default=2, ge=1, le=5)


# --- Pages & Health ---
@app.get("/", response_class=HTMLResponse)
def dashboard_page(request: Request) -> HTMLResponse:
    html = templates.get_template("dashboard.html").render({"request": request})
    return HTMLResponse(html)


@app.get("/alumni-feedback", response_class=HTMLResponse)
def alumni_feedback_page(request: Request) -> HTMLResponse:
    html = templates.get_template("alumni_feedback.html").render({"request": request})
    return HTMLResponse(html)


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "project": "Eupnea Brand, AI Visibility & Reputation Intelligence",
        "gemini_model": gemini_client.GEMINI_MODEL,
        "gemini_configured": gemini_client.is_gemini_configured(),
        "storage": db_store.get_storage_info(),
        "frameworks": framework_bridge.get_stack_telemetry(),
    }


@app.get("/api/overview")
def api_overview() -> Dict[str, Any]:
    metrics = scheduler_agent.compute_holistic_reputation_metrics()
    fleet_meta = fleet_50_orchestrator.list_50_agents()
    return {
        **metrics,
        "fleet": {
            "total_agents": fleet_meta["total_agents"],
            "active_working": fleet_meta["active_working"],
            "total_tasks_completed": fleet_meta["total_tasks_completed"],
            "wave_running": fleet_meta["wave_running"],
        },
        "brand_profile": seed_data.EUPNEA_CANONICAL_PROFILE,
        "gemini_configured": gemini_client.is_gemini_configured(),
        "storage": db_store.get_storage_info(),
        "frameworks": framework_bridge.get_stack_telemetry(),
    }


@app.post("/api/sweep/full")
def api_full_sweep() -> Dict[str, Any]:
    return scheduler_agent.run_full_autonomous_sweep(trigger_type="manual")


@app.post("/api/monitor/settings")
def api_monitor_settings(req: MonitorSettingsRequest) -> Dict[str, Any]:
    db_store.set_setting("auto_monitor_enabled", "1" if req.auto_monitor_enabled else "0")
    db_store.set_setting("monitor_interval_minutes", str(req.monitor_interval_minutes))
    return {
        "auto_monitor_enabled": req.auto_monitor_enabled,
        "monitor_interval_minutes": req.monitor_interval_minutes,
    }


# --- Room 2: AI Visibility & GEO Lab ---
@app.get("/api/ai-visibility/probes")
def api_get_probes() -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM ai_visibility_probes ORDER BY id DESC")
    finally:
        db.close()
    for r in rows:
        for src, dst in (("citations_json", "citations"), ("gaps_json", "gaps"), ("recommendations_json", "recommendations")):
            try:
                r[dst] = json.loads(r.get(src) or "[]")
            except Exception:
                r[dst] = []
    return {"probes": rows}


@app.post("/api/ai-visibility/probe")
def api_run_probe(req: ProbeRequest) -> Dict[str, Any]:
    return ai_visibility_agent.run_live_ai_probe(
        prompt=req.prompt.strip(),
        category=req.category,
        include_web_grounding=req.include_web_grounding,
    )


@app.get("/api/ai-visibility/audits")
def api_get_audits() -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM technical_geo_audits ORDER BY id DESC")
    finally:
        db.close()
    for r in rows:
        try:
            r["findings"] = json.loads(r.get("findings_json") or "[]")
        except Exception:
            r["findings"] = []
        try:
            r["generated_assets"] = json.loads(r.get("generated_assets_json") or "{}")
        except Exception:
            r["generated_assets"] = {}
    return {"audits": rows}


@app.post("/api/ai-visibility/audit")
def api_run_audit(req: AuditRequest) -> Dict[str, Any]:
    return ai_visibility_agent.audit_website_geo(req.target_url)


@app.get("/api/ai-visibility/assets")
def api_geo_assets(domain: str = Query(default="https://eupnea.co.uk/")) -> Dict[str, str]:
    return ai_visibility_agent.generate_geo_asset_bundle(domain)


@app.get("/api/ai-visibility/download/{asset_type}")
def api_download_geo_asset(asset_type: str, domain: str = Query(default="https://eupnea.co.uk/")) -> Response:
    assets = ai_visibility_agent.generate_geo_asset_bundle(domain)
    mapping = {
        "llms": (assets["llms_txt"], "text/plain; charset=utf-8", "llms.txt"),
        "llms-full": (assets["llms_full_txt"], "text/plain; charset=utf-8", "llms-full.txt"),
        "schema": (assets["schema_jsonld"], "application/json; charset=utf-8", "eupnea-schema.json"),
        "robots": (assets["robots_txt"], "text/plain; charset=utf-8", "robots.txt"),
        "wikidata": (assets["wikidata_brief"], "text/plain; charset=utf-8", "wikidata-eupnea.txt"),
        "webmcp": (assets["webmcp_actions_json"], "application/json; charset=utf-8", "webmcp-actions.json"),
    }
    if asset_type not in mapping:
        raise HTTPException(status_code=404, detail="Unknown asset type")
    content, media_type, fname = mapping[asset_type]
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


# --- Room 3: Web Listening & Engagement ---
@app.get("/api/web-mentions")
def api_get_mentions(
    classification: str = Query(default="all"),
    sentiment: str = Query(default="all"),
    status: str = Query(default="all"),
    q: str = Query(default=""),
) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM web_mentions ORDER BY relevance_score DESC, id DESC")
    finally:
        db.close()

    filtered = []
    q_low = q.strip().lower()
    for r in rows:
        if classification != "all" and r["classification"] != classification:
            continue
        if sentiment != "all" and r["sentiment"] != sentiment:
            continue
        if status != "all" and r["status"] != status:
            continue
        if q_low and q_low not in f"{r['title']} {r['snippet']} {r['source_platform']} {r['query_matched']}".lower():
            continue
        filtered.append(r)

    counts = {
        "all": len(rows),
        "Brand Mention": sum(1 for r in rows if r["classification"] == "Brand Mention"),
        "Accelerator Discussion": sum(1 for r in rows if r["classification"] == "Accelerator Discussion"),
        "Engagement Opportunity": sum(1 for r in rows if r["classification"] == "Engagement Opportunity"),
        "Entity Collision Noise": sum(1 for r in rows if r["classification"] == "Entity Collision Noise"),
    }
    return {"mentions": filtered, "counts": counts}


@app.post("/api/web-mentions/sweep")
def api_web_sweep(req: WebSweepRequest) -> Dict[str, Any]:
    return web_listener_agent.run_live_web_sweep(req.custom_keywords)


@app.post("/api/web-mentions/{mention_id}/draft-reply")
def api_draft_reply(
    req: DraftReplyRequest,
    mention_id: int = ApiPath(..., ge=1, le=2147483647),
) -> Dict[str, Any]:
    try:
        return web_listener_agent.draft_engagement_reply(mention_id, req.tone)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.patch("/api/web-mentions/{mention_id}")
def api_update_mention(
    req: MentionUpdateRequest,
    mention_id: int = ApiPath(..., ge=1, le=2147483647),
) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        row = db.query_one("SELECT * FROM web_mentions WHERE id = ?", (mention_id,))
        if not row:
            raise HTTPException(status_code=404, detail="Mention not found")
        new_status = req.status if req.status is not None else row["status"]
        new_reply = req.draft_reply if req.draft_reply is not None else row["draft_reply"]
        new_prio = req.engagement_priority if req.engagement_priority is not None else row["engagement_priority"]
        db.execute(
            "UPDATE web_mentions SET status = ?, draft_reply = ?, engagement_priority = ?, updated_at = ? WHERE id = ?",
            (new_status, new_reply, new_prio, db_store.utc_now_str(), mention_id),
        )
        db.commit()
        updated = db.query_one("SELECT * FROM web_mentions WHERE id = ?", (mention_id,))
    finally:
        db.close()
    return {"mention": updated}


@app.get("/api/web-mentions/export/csv")
def api_export_mentions_csv() -> Response:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM web_mentions ORDER BY relevance_score DESC, id DESC")
    finally:
        db.close()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Source", "Channel", "Classification", "Sentiment", "Score", "Status", "Title", "URL", "Draft Reply"])
    for r in rows:
        writer.writerow([
            r["id"], r["source_platform"], r["channel_type"], r["classification"], r["sentiment"],
            r["relevance_score"], r["status"], r["title"], r["url"], r["draft_reply"]
        ])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="eupnea_web_mentions.csv"'},
    )


@app.get("/api/watchlist")
def api_get_watchlist() -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        rules = db.query_all("SELECT * FROM watchlist_rules ORDER BY id ASC")
    finally:
        db.close()
    return {"rules": rules}


@app.post("/api/watchlist")
def api_add_watchlist(req: WatchlistCreateRequest) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        new_id = db.insert(
            "INSERT INTO watchlist_rules (keyword, category, source_scope, active, check_interval_hours, last_checked_at, hits_count) VALUES (?, ?, ?, 1, ?, '', 0)",
            (req.keyword.strip(), req.category, req.source_scope, req.check_interval_hours),
        )
        db.commit()
        row = db.query_one("SELECT * FROM watchlist_rules WHERE id = ?", (new_id,))
    finally:
        db.close()
    return {"rule": row}


@app.patch("/api/watchlist/{rule_id}/toggle")
def api_toggle_watchlist(rule_id: int = ApiPath(..., ge=1, le=2147483647)) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        row = db.query_one("SELECT * FROM watchlist_rules WHERE id = ?", (rule_id,))
        if not row:
            raise HTTPException(status_code=404, detail="Rule not found")
        nxt = 0 if int(row["active"] or 0) == 1 else 1
        db.execute("UPDATE watchlist_rules SET active = ? WHERE id = ?", (nxt, rule_id))
        db.commit()
    finally:
        db.close()
    return {"id": rule_id, "active": nxt}


@app.delete("/api/watchlist/{rule_id}")
def api_delete_watchlist(rule_id: int = ApiPath(..., ge=1, le=2147483647)) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        db.execute("DELETE FROM watchlist_rules WHERE id = ?", (rule_id,))
        db.commit()
    finally:
        db.close()
    return {"deleted": rule_id}


# --- Room 4: Holistic Reviews & Beyond Clutch ---
@app.get("/api/reviews/platforms")
def api_get_review_platforms() -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        platforms = db.query_all("SELECT * FROM review_platforms ORDER BY ai_citation_weight DESC, id ASC")
        items = db.query_all("SELECT * FROM reviews_and_campaigns ORDER BY id DESC")
    finally:
        db.close()
    return {"platforms": platforms, "reviews": items}


@app.post("/api/reviews/platforms/probe")
def api_probe_review_platforms(platform_id: Optional[int] = None) -> Dict[str, Any]:
    return reputation_reviews_agent.probe_review_platforms(platform_id)


@app.post("/api/reviews/platforms")
def api_add_review_platform(req: AddReviewPlatformRequest) -> Dict[str, Any]:
    db = db_store.get_db()
    now = db_store.utc_now_str()
    try:
        new_id = db.insert(
            """
            INSERT INTO review_platforms (
                platform_name, domain, profile_url, category, profile_status, rating,
                review_count, accelerator_mentions, da_score, ai_citation_weight,
                live_http_status, priority_tier, notes, last_checked_at
            ) VALUES (?, ?, ?, ?, 'Tracked', 0.0, 0, 0, 75, 78, 200, ?, ?, ?)
            """,
            (req.platform_name.strip(), req.domain.strip(), req.profile_url.strip(), req.category, req.priority_tier, req.notes, now),
        )
        db.commit()
    finally:
        db.close()
    reputation_reviews_agent.probe_review_platforms(new_id)
    return {"id": new_id, "status": "added"}


@app.post("/api/reviews/items/{review_id}/enrich")
def api_enrich_review(review_id: int = ApiPath(..., ge=1, le=2147483647)) -> Dict[str, Any]:
    try:
        return reputation_reviews_agent.draft_review_response_and_case_study(review_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/reviews/capture-campaign")
def api_capture_campaign(req: ReviewCampaignRequest) -> Dict[str, Any]:
    return reputation_reviews_agent.generate_review_capture_campaign(
        participant_name=req.participant_name.strip(),
        startup_name=req.startup_name.strip(),
        target_platform=req.target_platform,
        program_track=req.program_track,
    )


@app.post("/api/alumni-feedback")
def api_submit_alumni_feedback(req: AlumniFeedbackRequest) -> Dict[str, Any]:
    return reputation_reviews_agent.submit_alumni_feedback(
        reviewer_name=req.reviewer_name.strip(),
        reviewer_role=req.reviewer_role.strip(),
        company_sector=req.company_sector.strip(),
        platform_name=req.platform_name.strip(),
        rating=req.rating,
        quote_text=req.quote_text.strip(),
        program_track=req.program_track.strip(),
    )


# --- Room 5: Free & Affordable PR Platforms & Pitch Studio ---
@app.get("/api/pr/platforms")
def api_get_pr_platforms(
    cost_tier: str = Query(default="all"),
    category: str = Query(default="all"),
    status: str = Query(default="all"),
    min_score: int = Query(default=0, ge=0, le=100),
    q: str = Query(default=""),
) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM pr_platforms ORDER BY composite_score DESC, id ASC")
    finally:
        db.close()

    q_low = q.strip().lower()
    filtered = []
    for r in rows:
        if cost_tier != "all" and cost_tier.lower() not in (r["cost_tier"] or "").lower():
            continue
        if category != "all" and r["category"] != category:
            continue
        if status != "all" and r["status"] != status:
            continue
        if int(r["composite_score"] or 0) < min_score:
            continue
        if q_low and q_low not in f"{r['name']} {r['domain']} {r['category']} {r['notes']} {r['pricing_notes']}".lower():
            continue
        filtered.append(r)

    counts = {
        "all": len(rows),
        "Free": sum(1 for r in rows if "Free (£0)" in (r["cost_tier"] or "")),
        "Freemium": sum(1 for r in rows if "Freemium" in (r["cost_tier"] or "")),
        "Affordable": sum(1 for r in rows if "Affordable" in (r["cost_tier"] or "")),
        "Shortlisted": sum(1 for r in rows if r["status"] == "Shortlisted"),
        "Pitched": sum(1 for r in rows if r["status"] in ("Pitched", "Published")),
    }
    return {"platforms": filtered, "counts": counts}


@app.post("/api/pr/platforms/{platform_id}/verify")
def api_verify_pr_platform(platform_id: int = ApiPath(..., ge=1, le=2147483647)) -> Dict[str, Any]:
    try:
        return pr_platforms_agent.verify_pr_platform_live(platform_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/pr/platforms/discover")
def api_discover_pr_platforms(req: DiscoverPrRequest) -> Dict[str, Any]:
    return pr_platforms_agent.discover_new_pr_platforms(req.search_topic.strip())


@app.post("/api/pr/platforms")
def api_add_pr_platform(req: AddPrPlatformRequest) -> Dict[str, Any]:
    comp = seed_data._score_pr_platform(
        req.cost_tier, req.domain_authority, req.ai_citation_weight, req.accelerator_relevance, req.pitch_ease
    )
    now = db_store.utc_now_str()
    db = db_store.get_db()
    try:
        new_id = db.insert(
            """
            INSERT INTO pr_platforms (
                name, domain, submit_url, category, cost_tier, pricing_notes,
                domain_authority, ai_citation_weight, accelerator_relevance, pitch_ease,
                composite_score, intake_status, live_http_status, status,
                pitch_angle, generated_pitch, notes, last_verified_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending Verification', 200, 'Discovered', '', '', ?, ?)
            """,
            (
                req.name.strip(), req.domain.strip(), req.submit_url.strip(), req.category, req.cost_tier,
                req.pricing_notes, req.domain_authority, req.ai_citation_weight, req.accelerator_relevance,
                req.pitch_ease, comp, req.notes, now,
            ),
        )
        db.commit()
    finally:
        db.close()
    res = pr_platforms_agent.verify_pr_platform_live(new_id)
    return {"id": new_id, "composite_score": comp, **res}


@app.post("/api/pr/platforms/{platform_id}/pitch")
def api_generate_pr_pitch(
    req: GeneratePitchRequest,
    platform_id: int = ApiPath(..., ge=1, le=2147483647),
) -> Dict[str, Any]:
    try:
        return pr_platforms_agent.generate_pr_pitch(platform_id, req.campaign_angle.strip(), req.format_type)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.patch("/api/pr/platforms/{platform_id}")
def api_update_pr_platform(
    req: PrUpdateRequest,
    platform_id: int = ApiPath(..., ge=1, le=2147483647),
) -> Dict[str, Any]:
    db = db_store.get_db()
    try:
        row = db.query_one("SELECT * FROM pr_platforms WHERE id = ?", (platform_id,))
        if not row:
            raise HTTPException(status_code=404, detail="PR platform not found")
        db.execute(
            "UPDATE pr_platforms SET status = ?, notes = ?, generated_pitch = ?, last_verified_at = ? WHERE id = ?",
            (
                req.status if req.status is not None else row["status"],
                req.notes if req.notes is not None else row["notes"],
                req.generated_pitch if req.generated_pitch is not None else row["generated_pitch"],
                db_store.utc_now_str(),
                platform_id,
            ),
        )
        db.commit()
        updated = db.query_one("SELECT * FROM pr_platforms WHERE id = ?", (platform_id,))
    finally:
        db.close()
    return {"platform": updated}


@app.get("/api/pr/platforms/export/csv")
def api_export_pr_csv() -> Response:
    db = db_store.get_db()
    try:
        rows = db.query_all("SELECT * FROM pr_platforms ORDER BY composite_score DESC, id ASC")
    finally:
        db.close()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Name", "Domain", "Category", "Cost Tier", "Composite Score", "DA", "AI Citation Weight", "Status", "Intake Status", "Submit URL", "Notes"])
    for r in rows:
        writer.writerow([
            r["name"], r["domain"], r["category"], r["cost_tier"], r["composite_score"],
            r["domain_authority"], r["ai_citation_weight"], r["status"], r["intake_status"],
            r["submit_url"], r["notes"]
        ])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="eupnea_free_affordable_pr_platforms.csv"'},
    )


# --- Room 6: 50-Agent Browser-Use & Orchestration Fleet ---
@app.get("/api/fleet/agents")
def api_get_fleet_agents(
    division: str = Query(default="all"),
    status: str = Query(default="all"),
    q: str = Query(default=""),
) -> Dict[str, Any]:
    return fleet_50_orchestrator.list_50_agents(division=division, status=status, q=q)


@app.post("/api/fleet/run")
def api_run_fleet_wave(req: FleetRunRequest) -> Dict[str, Any]:
    return fleet_50_orchestrator.run_50_agent_wave(division=req.division, trigger_type="manual")


@app.post("/api/fleet/agents/{agent_id}/run")
def api_run_single_agent(
    agent_id: str = ApiPath(..., pattern=r"^AG-\d{2}$"),
) -> Dict[str, Any]:
    try:
        return fleet_50_orchestrator.run_single_agent(agent_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/api/fleet/training-status")
def api_get_training_status() -> Dict[str, Any]:
    return langgraph_trainer_optimizer.get_latest_training_status()


@app.post("/api/fleet/train-optimize")
def api_train_optimize_fleet(req: TrainOptimizeRequest) -> Dict[str, Any]:
    return langgraph_trainer_optimizer.run_langgraph_training_and_optimization(max_iterations=req.max_iterations)
