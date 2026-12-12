"""
Mandatory Agent Frameworks Bridge (agent_frameworks + browser-use + mem0 + langgraph + instructor).
Connects cleanly to workspace ./agent_frameworks and ./browser-use when running locally,
and provides lightweight cloud-compatible wrappers when deployed standalone on Render.
"""

import os
import sys
import httpx
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent
AGENT_FRAMEWORKS_DIR = WORKSPACE_ROOT / "agent_frameworks"

if AGENT_FRAMEWORKS_DIR.exists() and str(AGENT_FRAMEWORKS_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_FRAMEWORKS_DIR))

try:
    from browser_use_engine import BrowserUseEngine as _WorkspaceBrowserUse
    from mem0_memory_layer import AgentMemoryHub as _WorkspaceMemoryHub
    from langgraph_self_healing import SelfHealingCodeRunner as _WorkspaceLangGraph
    from instructor_schema_guard import SchemaGuard as _WorkspaceSchemaGuard
    WORKSPACE_FRAMEWORKS_AVAILABLE = True
except Exception:
    _WorkspaceBrowserUse = None
    _WorkspaceMemoryHub = None
    _WorkspaceLangGraph = None
    _WorkspaceSchemaGuard = None
    WORKSPACE_FRAMEWORKS_AVAILABLE = False


CANONICAL_EUPNEA_MEMORY: List[str] = [
    "Brand Name: Eupnea (Eupnea Ltd), boutique management consultancy founded in 2016 in London, UK by Panagiotis Dimitrelis (ex-HSBC, ZenithOptimedia).",
    "Eupnea Accelerator Program: 8-week, consulting-led online-delivered UK market-entry and scale-up accelerator for Pre-seed to Series A startups.",
    "Accelerator Terms: No participation fee; normally 8 cohort places; foreign startups commit to UK incorporation within 150 days (<£1K incorporation fee) and receive 2+ years of post-program monthly advisory support.",
    "Primary External Review Anchor: Clutch.co (https://clutch.co/profile/eupnea) alongside expansion targets F6S, G2, Trustpilot, GoodFirms, Crunchbase, and Google Business Profile.",
    "Entity Disambiguation Rule: Always distinguish Eupnea Ltd & Eupnea Accelerator (London business consultancy & startup accelerator) from biological 'eupnea' (normal breathing) and 'Eupnea Linux' (Chromebook OS).",
    "Commitments & Contact: UN Global Compact (UNGC) signatory, Eden Reforestation partnership, +44 203 026 1523, clientservices@eupnea.co.uk.",
]


class EupneaBrandMemory:
    """Persistent brand memory backed by Mem0 when available locally, plus deterministic brand anchors."""

    def __init__(self, user_id: str = "eupnea_brand_reputation") -> None:
        self.user_id = user_id
        self._local_facts = list(CANONICAL_EUPNEA_MEMORY)
        self._mem0 = None
        if _WorkspaceMemoryHub is not None:
            try:
                self._mem0 = _WorkspaceMemoryHub(user_id=user_id)
                existing = self._mem0.get_all_context() or ""
                if "Eupnea Accelerator Program" not in existing:
                    for fact in CANONICAL_EUPNEA_MEMORY:
                        self._mem0.add_memory(fact)
            except Exception:
                self._mem0 = None

    def get_brand_context(self) -> str:
        if self._mem0 is not None:
            try:
                ctx = self._mem0.get_all_context()
                if ctx:
                    return ctx
            except Exception:
                pass
        return "\n".join(f"- {f}" for f in self._local_facts)

    def remember(self, note: str) -> None:
        if note and note not in self._local_facts:
            self._local_facts.append(note)
        if self._mem0 is not None:
            try:
                self._mem0.add_memory(note)
            except Exception:
                pass


class ResilientProbeEngine:
    """
    Browser-Use + Cyclic Self-Healing HTTP Probe wrapper.
    Uses workspace BrowserUseEngine status/profiles locally and resilient httpx fallback in slim cloud containers.
    """

    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-GB,en;q=0.9",
    }

    def __init__(self, agent_id: str = "eupnea_brand_reputation") -> None:
        self.agent_id = agent_id
        self.browser_status = (
            _WorkspaceBrowserUse.get_runtime_status(agent_id)
            if _WorkspaceBrowserUse is not None
            else {
                "agent_id": agent_id,
                "browser_use_loaded": False,
                "chromium_available": False,
                "engine_mode": "Cloud Resilient HTTP + DOM Probe",
            }
        )

    def fetch_url_with_retry(self, url: str, timeout: float = 10.0, max_retries: int = 2) -> Dict[str, Any]:
        """Cyclic retry loop (LangGraph pattern) attempting direct GET and trailing-slash/www healing."""
        candidates = [url.strip()]
        if url.startswith("https://") and not url.startswith("https://www."):
            candidates.append(url.replace("https://", "https://www.", 1))
        last_err = ""
        for attempt_url in candidates[:max_retries + 1]:
            try:
                hdrs = dict(self.DEFAULT_HEADERS)
                if "wikidata.org" in attempt_url or "wikipedia.org" in attempt_url:
                    hdrs["User-Agent"] = "EupneaBrandMonitor/1.0 (https://eupnea.co.uk; clientservices@eupnea.co.uk)"
                with httpx.Client(timeout=timeout, follow_redirects=True, headers=hdrs) as client:
                    resp = client.get(attempt_url)
                    return {
                        "ok": resp.status_code < 400,
                        "status_code": resp.status_code,
                        "final_url": str(resp.url),
                        "text": resp.text,
                        "error": "",
                    }
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {str(exc)[:120]}"
        return {
            "ok": False,
            "status_code": 0,
            "final_url": url,
            "text": "",
            "error": last_err,
        }


def get_stack_telemetry() -> Dict[str, Any]:
    probe = ResilientProbeEngine()
    return {
        "workspace_frameworks_loaded": WORKSPACE_FRAMEWORKS_AVAILABLE,
        "browser_engine": probe.browser_status,
        "memory_layer": "Mem0 Brand Memory Hub" if _WorkspaceMemoryHub else "Canonical Brand Memory Store",
        "healing_loop": "LangGraph Cyclic Probe" if _WorkspaceLangGraph else "Deterministic Retry Loop",
        "schema_guard": "Instructor Pydantic Guard" if _WorkspaceSchemaGuard else "Pydantic v2 Schema Guard",
    }
