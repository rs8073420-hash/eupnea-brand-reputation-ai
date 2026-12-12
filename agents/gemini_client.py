"""
Strict Gemini 4 Hydrogen Client via official Google v1beta/interactions API.
Loads GEMINI_API_KEY from project .env, workspace .env, or environment variables,
and includes safe JSON extraction + graceful deterministic fallback.
"""

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import httpx
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent

for env_path in (PROJECT_ROOT / ".env", WORKSPACE_ROOT / ".env"):
    if env_path.exists():
        load_dotenv(env_path, override=False)

GEMINI_MODEL = "gemini-4-hydrogen"
INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_gemini_api_key() -> str:
    for env_path in (PROJECT_ROOT / ".env", WORKSPACE_ROOT / ".env"):
        if env_path.exists():
            load_dotenv(env_path, override=False)
    return (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()


def is_gemini_configured() -> bool:
    return bool(get_gemini_api_key())


def _extract_interaction_text(data: Dict[str, Any]) -> str:
    if not isinstance(data, dict):
        return ""
    if data.get("output_text"):
        return str(data["output_text"]).strip()
    for container_key in ("steps", "outputs"):
        for item in reversed(data.get(container_key) or []):
            if not isinstance(item, dict):
                continue
            if item.get("type") == "text" and item.get("text"):
                return str(item["text"]).strip()
            for part in item.get("content") or []:
                if isinstance(part, dict) and part.get("text"):
                    return str(part["text"]).strip()
    return ""


def call_gemini_hydrogen(
    prompt: str,
    system_instruction: Optional[str] = None,
    thinking_level: str = "low",
    timeout: float = 16.0,
) -> Tuple[Optional[str], str]:
    """
    Calls Gemini 4 Hydrogen exclusively via Google v1beta/interactions.
    Returns (response_text_or_none, status_label).
    """
    api_key = get_gemini_api_key()
    if not api_key:
        return None, "deterministic_fallback (no_api_key)"

    payload: Dict[str, Any] = {
        "model": GEMINI_MODEL,
        "input": prompt,
        "generation_config": {"thinking_level": thinking_level},
    }
    if system_instruction:
        payload["system_instruction"] = system_instruction

    last_status = "unknown"
    for attempt in range(2):
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    INTERACTIONS_URL,
                    headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                    json=payload,
                )
                if resp.status_code == 200:
                    text = _extract_interaction_text(resp.json())
                    if text:
                        return text, f"{GEMINI_MODEL} (v1beta/interactions)"
                    last_status = "empty_output"
                else:
                    last_status = f"http_{resp.status_code}"
                    if resp.status_code in (429, 500, 502, 503) and attempt == 0:
                        import time as _t
                        _t.sleep(1.2)
                        continue
                    break
        except Exception as exc:
            last_status = type(exc).__name__
            if attempt == 0:
                continue
    return None, f"deterministic_fallback ({last_status})"


def extract_json_object(raw_text: Optional[str]) -> Optional[Dict[str, Any]]:
    """Safely extracts the first JSON object from an LLM response."""
    if not raw_text:
        return None
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.S)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"(\{.*\})", cleaned, re.S)
        if brace_match:
            cleaned = brace_match.group(1)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None
