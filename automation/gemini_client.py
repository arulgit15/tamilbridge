"""
Google Gemini Free-Tier Client for TamilBridge.
Uses the official Gemini REST API with exponential backoff for free-tier RPM/RPD limits.
"""

import json
import os
import re
import time
import requests


DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiError(RuntimeError):
    """Raised when Gemini API calls fail after retries."""


def is_configured() -> bool:
    return bool(os.environ.get("GOOGLE_API_KEY", "").strip())


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def generate_json(
    prompt: str,
    system_instruction: str = "",
    temperature: float = 0.4,
    max_retries: int = 3,
    model: str | None = None,
) -> dict:
    """Call Gemini free-tier generateContent and return parsed JSON."""
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        raise GeminiError("GOOGLE_API_KEY is not set.")

    model_name = model or DEFAULT_MODEL
    url = f"{API_BASE}/{model_name}:generateContent?key={api_key}"

    payload: dict = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "responseMimeType": "application/json",
        },
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.post(url, json=payload, timeout=60)
            if resp.status_code in (429, 500, 503):
                wait_sec = min(30, 3 * (2 ** (attempt - 1)))
                time.sleep(wait_sec)
                last_err = GeminiError(f"HTTP {resp.status_code}: {resp.text[:300]}")
                continue
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates") or []
            if not candidates:
                raise GeminiError(f"Empty Gemini response: {data}")
            raw_text = candidates[0]["content"]["parts"][0]["text"]
            return _extract_json(raw_text)
        except Exception as exc:
            last_err = exc
            if attempt < max_retries:
                time.sleep(2 * attempt)

    raise GeminiError(f"Gemini call failed after {max_retries} attempts: {last_err}")
