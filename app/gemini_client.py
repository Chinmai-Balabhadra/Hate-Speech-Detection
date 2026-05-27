"""Optional Gemini integration for secondary reasoning or future transcription."""

from __future__ import annotations

import os
from typing import Any

import requests

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
GEMINI_TIMEOUT_SECONDS = float(os.environ.get("GEMINI_TIMEOUT_SECONDS", "15"))


def gemini_available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))


def _api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY or GOOGLE_API_KEY to enable Gemini.")
    return key


def analyze_with_gemini(text: str, local_prediction: dict[str, Any]) -> dict[str, Any]:
    """Call Gemini as an optional second-opinion explainer.

    The local trained model remains the source of record for the app's label and
    probabilities. Gemini output is returned separately so it cannot silently
    override calibrated local inference.
    """
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={_api_key()}"
    )
    prompt = (
        "You are reviewing a multilingual hate speech classifier output. "
        "Do not invent probabilities. Briefly assess whether the local model "
        "prediction seems reasonable and mention any moderation caveats.\n\n"
        f"Text: {text}\n"
        f"Local label: {local_prediction.get('label')}\n"
        f"Local probabilities: {local_prediction.get('probabilities')}\n"
        f"Detected language: {local_prediction.get('language', {}).get('name')}\n"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    response = requests.post(url, json=payload, timeout=GEMINI_TIMEOUT_SECONDS)
    response.raise_for_status()
    data = response.json()
    candidates = data.get("candidates", [])
    text_out = ""
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        text_out = " ".join(part.get("text", "") for part in parts).strip()
    return {
        "provider": "gemini",
        "model": GEMINI_MODEL,
        "available": True,
        "review": text_out,
    }
