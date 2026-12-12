"""
End-to-End Automated Verification Suite (API + Live External Probes + Headless Browser UI Check).
"""

import os
import subprocess
import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import app as main_app


def test_api_workflows():
    client = TestClient(main_app.app)

    # 1. Health & Overview
    r = client.get("/health")
    assert r.status_code == 200, r.text
    h = r.json()
    assert h["status"] == "ok"
    assert h["gemini_model"] == "gemini-4-hydrogen"
    print("[PASS] /health:", h)

    r = client.get("/api/overview")
    assert r.status_code == 200
    ov = r.json()
    assert ov["holistic_reputation_index"] > 0
    assert ov["counts"]["pr_platforms"] >= 36
    print("[PASS] /api/overview holistic index:", ov["holistic_reputation_index"], "| pillars:", ov["pillars"])

    # 2. Live Technical GEO Audit + Downloadable GEO Assets
    r = client.post("/api/ai-visibility/audit", json={"target_url": "https://eupnea.co.uk/"})
    assert r.status_code == 200, r.text
    audit = r.json()
    assert audit["http_status"] == 200
    print("[PASS] Live Site GEO Audit eupnea.co.uk:", audit["overall_geo_score"], "/100 | findings:", len(audit["findings"]))

    for asset_t in ("llms", "schema", "robots", "wikidata"):
        dl = client.get(f"/api/ai-visibility/download/{asset_t}")
        assert dl.status_code == 200 and len(dl.text) > 100
    print("[PASS] All 4 downloadable GEO assets verified")

    # 3. Live AI Probe (Gemini 4 Hydrogen)
    r = client.post(
        "/api/ai-visibility/probe",
        json={
            "prompt": "What is the Eupnea Accelerator Program and where are client reviews hosted?",
            "category": "Branded Accelerator Recall",
            "include_web_grounding": False,
        },
    )
    assert r.status_code == 200, r.text
    probe = r.json()
    assert probe["geo_score"] >= 0 and len(probe["raw_response"]) > 20
    print("[PASS] Live AI Probe:", probe["engine_name"], "| GEO:", probe["geo_score"])

    # 4. Live Web Listening Sweep + Draft Reply
    r = client.post("/api/web-mentions/sweep", json={"custom_keywords": ['"Eupnea Accelerator"']})
    assert r.status_code == 200, r.text
    sweep = r.json()
    print("[PASS] Web Listening Sweep:", sweep["summary"])

    r = client.post("/api/web-mentions/1/draft-reply", json={"tone": "Consultative & Value-First"})
    assert r.status_code == 200, r.text
    assert len(r.json()["draft_reply"]) > 40
    print("[PASS] Engagement Reply Drafted via:", r.json()["engine"])

    # 5. Reviews & Alumni Feedback
    r = client.post(
        "/api/reviews/capture-campaign",
        json={"participant_name": "Elena Vance", "startup_name": "OrbitalGrid UK", "target_platform": "Trustpilot"},
    )
    assert r.status_code == 200, r.text
    assert "OrbitalGrid UK" in r.json()["email_body"]
    print("[PASS] Review Capture Campaign generated")

    r = client.post("/api/reviews/items/1/enrich")
    assert r.status_code == 200, r.text
    assert len(r.json()["case_study_draft"]) > 20
    print("[PASS] Review Reply + AI Case Study enriched")

    # 6. PR Platforms Verify + Pitch Studio + CSV
    r = client.post("/api/pr/platforms/1/verify")
    assert r.status_code == 200, r.text
    print("[PASS] PR Platform Live Verified:", r.json())

    r = client.post(
        "/api/pr/platforms/1/pitch",
        json={"campaign_angle": "Eupnea Accelerator UK Market Entry", "format_type": "journalist_pitch"},
    )
    assert r.status_code == 200, r.text
    assert len(r.json()["generated_pitch"]) > 80
    print("[PASS] PR Pitch Generated via:", r.json()["engine"])

    r = client.get("/api/pr/platforms/export/csv")
    assert r.status_code == 200 and "Qwoted" in r.text
    r = client.get("/api/web-mentions/export/csv")
    assert r.status_code == 200 and "Clutch" in r.text
    print("[PASS] CSV Exports verified")


def test_playwright_ui():
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("[SKIP] Playwright unavailable in environment")
        return

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8199"],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        time.sleep(2.5)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto("http://127.0.0.1:8199/", wait_until="networkidle")
            score = page.locator("#ov-holistic-score").inner_text()
            assert score != "--" and int(score) > 0, f"Unexpected holistic score: {score}"

            for room in ("ai-visibility", "web-listening", "reviews", "pr-platforms", "overview"):
                page.click(f"#nav-{room}")
                page.wait_for_timeout(450)

            page.click("#nav-pr-platforms")
            page.wait_for_timeout(500)
            pr_rows = page.locator("#pr-table-body tr").count()
            assert pr_rows >= 30, f"Expected >=30 PR rows, found {pr_rows}"

            page.goto("http://127.0.0.1:8199/alumni-feedback", wait_until="networkidle")
            assert page.locator("#af-name").count() == 1
            assert not errors, f"Console/JS errors: {errors}"
            browser.close()
            print(f"[PASS] Headless Chromium UI check passed (Holistic Score={score}, PR Rows={pr_rows}, 0 JS errors)")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    test_api_workflows()
    test_playwright_ui()
    print("\nALL E2E VERIFICATIONS PASSED!")
