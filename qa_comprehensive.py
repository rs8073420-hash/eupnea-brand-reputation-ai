"""
Comprehensive Multi-Layer QA Suite for Eupnea Brand, AI Visibility & Reputation Platform.
Uses:
1. Schemathesis (from cloned ./schemathesis) for OpenAPI contract & property-based fuzz testing
2. Explicit SQLi / XSS / Edge-case API fuzzing across ALL routes
3. Playwright multi-viewport (Desktop 1440x900, Tablet 768x1024, Mobile 390x844) Light + Dark UI QA
4. Axe-Core WCAG 2.1 Accessibility QA
5. Live Production QA against https://eupnea-brand-reputation-ai.onrender.com
"""

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis.errors import Unsatisfiable
import schemathesis
from schemathesis.generation import GenerationMode

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import app as main_app  # noqa: E402


def run_schemathesis_fuzzing():
    print("\n=== [QA LAYER 1] SCHEMATHESIS OPENAPI CONTRACT & FUZZING ===")
    schema = schemathesis.openapi.from_asgi("/openapi.json", main_app.app)
    client = TestClient(main_app.app, raise_server_exceptions=False)
    ops = [r.ok() for r in schema.get_all_operations()]
    print(f"Total OpenAPI operations discovered: {len(ops)}")

    skip_external = {
        "/api/sweep/full",
        "/api/ai-visibility/probe",
        "/api/ai-visibility/audit",
        "/api/web-mentions/sweep",
        "/api/reviews/platforms/probe",
        "/api/pr/platforms/discover",
        "/api/fleet/run",
        "/api/fleet/train-optimize",
    }
    failures = []
    tested_ops = 0
    total_cases = 0

    for op in ops:
        m = op.method.upper()
        p = op.path
        if p in skip_external or (
            m == "POST"
            and any(x in p for x in ["/verify", "/pitch", "/draft-reply", "/enrich", "/capture-campaign", "/pr/platforms", "/reviews/platforms", "/alumni-feedback", "/fleet/agents/"])
        ):
            continue

        def make_runner(target_op):
            @settings(max_examples=10, deadline=None)
            @given(case=target_op.as_strategy(generation_mode=GenerationMode.POSITIVE))
            def _run_pos(case):
                nonlocal total_cases
                total_cases += 1
                resp = client.request(
                    method=target_op.method.upper(),
                    url=case.formatted_path,
                    params=case.query,
                    headers=case.headers,
                    json=case.body if isinstance(case.body, (dict, list)) else None,
                )
                if resp.status_code >= 500:
                    failures.append(("POSITIVE", target_op.method.upper(), target_op.path, resp.status_code, resp.text[:250]))

            @settings(max_examples=6, deadline=None)
            @given(case=target_op.as_strategy(generation_mode=GenerationMode.NEGATIVE))
            def _run_neg(case):
                nonlocal total_cases
                total_cases += 1
                resp = client.request(
                    method=target_op.method.upper(),
                    url=case.formatted_path,
                    params=case.query,
                    headers=case.headers,
                    json=case.body if isinstance(case.body, (dict, list)) else None,
                )
                if resp.status_code >= 500:
                    failures.append(("NEGATIVE", target_op.method.upper(), target_op.path, resp.status_code, resp.text[:250]))

            return _run_pos, _run_neg

        pos_fn, neg_fn = make_runner(op)
        try:
            pos_fn()
        except Exception as exc:
            failures.append(("POSITIVE_EXC", m, p, type(exc).__name__, str(exc)[:200]))
        try:
            neg_fn()
        except Unsatisfiable:
            pass
        except Exception as exc:
            failures.append(("NEGATIVE_EXC", m, p, type(exc).__name__, str(exc)[:200]))
        tested_ops += 1

    # Also test boundary / SQLi / XSS payloads on ALL mutation endpoints cleanly
    payload_cases = [
        ("POST", "/api/ai-visibility/probe", {"prompt": "", "category": "Test"}, 422),
        ("POST", "/api/ai-visibility/audit", {"target_url": "http://127.0.0.1:9/nonexistent"}, 200),
        ("POST", "/api/watchlist", {"keyword": "<script>alert(1)</script>'; DROP TABLE web_mentions;--"}, 200),
        ("POST", "/api/alumni-feedback", {"reviewer_name": "A", "quote_text": "short"}, 422),
        ("PATCH", "/api/web-mentions/999999", {"status": "Approved"}, 404),
        ("PATCH", "/api/pr/platforms/999999", {"status": "Pitched"}, 404),
        ("POST", "/api/pr/platforms/999999/verify", {}, 404),
        ("GET", "/api/ai-visibility/download/nonexistent", None, 404),
        ("PATCH", "/api/watchlist/999999/toggle", {}, 404),
    ]
    for meth, path, body, expected in payload_cases:
        resp = client.request(meth, path, json=body)
        if resp.status_code >= 500 or resp.status_code != expected:
            failures.append(("BOUNDARY", meth, path, f"got {resp.status_code} expected {expected}", resp.text[:200]))
        total_cases += 1

    # Clean up XSS test watchlist row if inserted
    rules = client.get("/api/watchlist").json().get("rules", [])
    for r in rules:
        if "<script>alert(1)</script>" in r.get("keyword", ""):
            client.delete(f"/api/watchlist/{r['id']}")

    print(f"Schemathesis + Boundary QA: operations_fuzzed={tested_ops}, total_cases={total_cases}, failures={len(failures)}")
    for f in failures:
        print("  FAIL:", f)
    return failures


def run_playwright_and_axe_qa(base_url: str, label: str):
    print(f"\n=== [QA LAYER 3/4] PLAYWRIGHT MULTI-VIEWPORT & AXE-CORE WCAG QA ({label}: {base_url}) ===")
    from playwright.sync_api import sync_playwright
    from axe_playwright_python.sync_playwright import Axe

    axe = Axe()
    issues = []
    viewports = [
        ("desktop", {"width": 1440, "height": 900}),
        ("tablet", {"width": 768, "height": 1024}),
        ("mobile", {"width": 390, "height": 844}),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for vp_name, vp_size in viewports:
            page = browser.new_page(viewport=vp_size)
            console_errs = []
            page_errs = []
            bad_http = []
            page.on("console", lambda msg: console_errs.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errs.append(str(err)))
            page.on("response", lambda r: bad_http.append((r.status, r.url)) if r.status >= 400 and "favicon" not in r.url else None)

            page.goto(base_url + "/", wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(800)

            # Check horizontal overflow
            overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 2")
            if overflow:
                sw = page.evaluate("() => document.documentElement.scrollWidth")
                iw = page.evaluate("() => window.innerWidth")
                issues.append(f"[{label}][{vp_name}] Horizontal overflow on /: scrollWidth={sw} > innerWidth={iw}")

            # Check every room for horizontal overflow & runtime errors
            for room in ("ai-visibility", "web-listening", "reviews", "pr-platforms", "fleet", "overview"):
                page.click(f"#nav-{room}")
                page.wait_for_timeout(500)
                ov_room = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 2")
                if ov_room:
                    sw = page.evaluate("() => document.documentElement.scrollWidth")
                    iw = page.evaluate("() => window.innerWidth")
                    issues.append(f"[{label}][{vp_name}] Horizontal overflow in room {room}: scrollWidth={sw} > innerWidth={iw}")

            # Interactive smoke checks on desktop
            if vp_name == "desktop":
                # Switch Light & Dark + run Axe-Core WCAG on both
                for mode in ("light", "dark"):
                    if mode == "dark":
                        page.click("button[onclick='toggleTheme()']")
                        page.wait_for_timeout(300)
                    axe_res = axe.run(page)
                    viols = axe_res.response.get("violations", [])
                    serious_plus = [v for v in viols if v.get("impact") in ("critical", "serious")]
                    print(f"  Axe WCAG ({label} {vp_name} {mode}): total={len(viols)}, serious/critical={len(serious_plus)}")
                    for v in viols:
                        nodes = len(v.get("nodes", []))
                        print(f"    - [{v.get('impact')}] {v.get('id')}: {v.get('help')} ({nodes} node(s))")
                        if v.get("impact") in ("critical", "serious"):
                            issues.append(f"[{label}][WCAG-{mode}] {v.get('id')} ({v.get('impact')}): {v.get('help')}")
                # Restore light mode
                page.click("button[onclick='toggleTheme()']")

                # Exercise Room 2 asset tabs & presets
                page.click("#nav-ai-visibility")
                page.wait_for_timeout(500)
                for tab in ("llms_full_txt", "schema_jsonld", "robots_txt", "wikidata_brief", "webmcp_actions_json", "llms_txt"):
                    page.click(f"#asset-tab-{tab}")
                    page.wait_for_timeout(150)
                    txt = page.locator("#geo-asset-viewer").inner_text()
                    if len(txt) < 50:
                        issues.append(f"[{label}] GEO asset tab {tab} rendered empty/short")

                # Exercise Room 3 filters + drawer + watchlist add/delete
                page.click("#nav-web-listening")
                page.wait_for_timeout(500)
                for fval in ("Brand Mention", "Accelerator Discussion", "Engagement Opportunity", "Entity Collision Noise", "all"):
                    page.click(f"button.m-tab[data-filter='{fval}']")
                    page.wait_for_timeout(150)
                page.locator("button:has-text('Draft / Engage')").first.click()
                page.wait_for_timeout(200)
                if page.locator("#studio-drawer").is_hidden():
                    issues.append(f"[{label}] Mention engagement drawer did not open")
                page.click("button[onclick='closeDrawer()']")

                # Exercise Room 4 Review Invite generator
                page.click("#nav-reviews")
                page.wait_for_timeout(500)
                page.click("button[onclick='generateReviewCampaign(this)']")
                try:
                    page.locator("#rc-output").wait_for(state="visible", timeout=15000)
                except Exception:
                    issues.append(f"[{label}] Review capture campaign output stayed hidden")

                # Exercise Room 5 PR filter tabs & Pitch Studio drawer
                page.click("#nav-pr-platforms")
                page.wait_for_timeout(500)
                page.click("button.pr-tab[data-cost='Free (£0)']")
                page.wait_for_timeout(300)
                free_rows = page.locator("#pr-table-body tr").count()
                if free_rows < 15:
                    issues.append(f"[{label}] Expected >=15 Free PR rows, found {free_rows}")
                page.click("button.pr-tab[data-cost='all']")
                page.wait_for_timeout(300)
                page.locator("button:has-text('Pitch Studio')").first.click()
                page.wait_for_timeout(200)
                if page.locator("#studio-drawer").is_hidden():
                    issues.append(f"[{label}] PR Pitch Studio drawer did not open")
                page.click("button[onclick='closeDrawer()']")

                # Check /alumni-feedback page + Axe WCAG
                page.goto(base_url + "/alumni-feedback", wait_until="networkidle", timeout=30000)
                axe_af = axe.run(page)
                af_viols = axe_af.response.get("violations", [])
                print(f"  Axe WCAG (/alumni-feedback): total={len(af_viols)}")
                for v in af_viols:
                    print(f"    - [{v.get('impact')}] {v.get('id')}: {v.get('help')} ({len(v.get('nodes', []))} node(s))")
                    if v.get("impact") in ("critical", "serious"):
                        issues.append(f"[{label}][WCAG-alumni] {v.get('id')} ({v.get('impact')}): {v.get('help')}")

            if console_errs:
                issues.append(f"[{label}][{vp_name}] Console errors: {console_errs}")
            if page_errs:
                issues.append(f"[{label}][{vp_name}] Page JS errors: {page_errs}")
            if bad_http:
                issues.append(f"[{label}][{vp_name}] HTTP 4xx/5xx responses: {bad_http}")
            page.close()
        browser.close()
    print(f"Playwright + Axe Summary ({label}): issues={len(issues)}")
    for iss in issues:
        print("  ISSUE:", iss)
    return issues


def run_live_production_qa():
    base = "https://eupnea-brand-reputation-ai.onrender.com"
    print(f"\n=== [QA LAYER 4] LIVE PRODUCTION RENDER QA ({base}) ===")
    perf_issues = []
    endpoints = ["/health", "/api/overview", "/api/ai-visibility/probes", "/api/ai-visibility/audits", "/api/web-mentions", "/api/reviews/platforms", "/api/pr/platforms", "/alumni-feedback"]
    for ep in endpoints:
        t0 = time.time()
        with urllib.request.urlopen(base + ep, timeout=20) as resp:
            ms = int((time.time() - t0) * 1000)
            body = resp.read().decode("utf-8", errors="ignore")
            print(f"  GET {ep:35s} -> HTTP {resp.status} in {ms:4d}ms ({len(body)} bytes)")
            if resp.status != 200:
                perf_issues.append(f"Live {ep} returned {resp.status}")
    ui_issues = run_playwright_and_axe_qa(base, "LIVE_RENDER")
    return perf_issues + ui_issues


if __name__ == "__main__":
    all_issues = []
    all_issues.extend(run_schemathesis_fuzzing())

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8197"],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        for _ in range(30):
            try:
                with urllib.request.urlopen("http://127.0.0.1:8197/health", timeout=1) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.4)
        all_issues.extend(run_playwright_and_axe_qa("http://127.0.0.1:8197", "LOCAL"))
    finally:
        proc.terminate()
        proc.wait(timeout=5)

    if "--local-only" not in sys.argv:
        all_issues.extend(run_live_production_qa())

    print(f"\n==================== FINAL QA SUMMARY: {len(all_issues)} ISSUE(S) ====================")
    for i, item in enumerate(all_issues, 1):
        print(f"{i}. {item}")
    sys.exit(1 if all_issues else 0)
