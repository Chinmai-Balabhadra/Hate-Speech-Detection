"""Language detection and script-aware heuristics for multilingual hate speech analysis."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

try:
    from langdetect import DetectorFactory, detect_langs
    DetectorFactory.seed = 42
    _HAS_LANGDETECT = True
except ImportError:  # pragma: no cover
    _HAS_LANGDETECT = False

SCRIPT_PATTERNS = {
    "hi": re.compile(r"[\u0900-\u097F]"),
    "ta": re.compile(r"[\u0B80-\u0BFF]"),
    "te": re.compile(r"[\u0C00-\u0C7F]"),
}

LANG_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "mixed": "Mixed / Code-switched",
    "unknown": "Unknown",
}

TRANSLITERATED_HINTS = {
    "hi": {"hai", "hain", "nahi", "tum", "aap", "kya", "kaise", "chup", "pagal", "ganda"},
    "te": {"nuvvu", "meeru", "ledu", "enti", "ra", "rey", "cheppandi", "vaddu", "manchi", "chala"},
    "ta": {"nee", "neenga", "illa", "enna", "dei", "poda", "loosu", "mokka", "romba", "nalla"},
}


@dataclass(frozen=True)
class LanguageResult:
    code: str
    name: str
    confidence: float
    scripts: dict[str, int]
    detection: str


def _detect_langdetect(text: str) -> tuple[str, float] | None:
    if not _HAS_LANGDETECT or not text.strip():
        return None
    try:
        langs = detect_langs(text)
    except Exception:
        return None
    if not langs:
        return None
    best = langs[0]
    code = best.lang
    confidence = float(best.prob)
    if code.startswith("en"):
        return "en", confidence
    if code.startswith("hi"):
        return "hi", confidence
    return None


def detect_language(text: str) -> LanguageResult:
    if not text or not text.strip():
        return LanguageResult("unknown", LANG_NAMES["unknown"], 0.0, {}, "empty")

    scripts = {code: len(pattern.findall(text)) for code, pattern in SCRIPT_PATTERNS.items()}
    latin_count = sum(1 for char in text.lower() if "a" <= char <= "z")
    tokens = set(re.findall(r"[a-z]+", text.lower()))
    transliteration_scores = {
        code: len(tokens & hints) for code, hints in TRANSLITERATED_HINTS.items()
    }

    detected = _detect_langdetect(text)
    if detected:
        code, confidence = detected
    else:
        code, confidence = "unknown", 0.0

    non_latin = [code for code, count in scripts.items() if count > 0]
    if len(non_latin) > 1 or (non_latin and latin_count > 12):
        return LanguageResult("mixed", LANG_NAMES["mixed"], 0.82, {**scripts, "en": latin_count}, "script+hints")

    if non_latin:
        lang = non_latin[0]
        total = max(sum(scripts.values()) + latin_count, 1)
        confidence_score = min(0.98, scripts[lang] / total + 0.18)
        return LanguageResult(lang, LANG_NAMES[lang], round(confidence_score, 3), {**scripts, "en": latin_count}, "script")

    best_translit = max(transliteration_scores, key=transliteration_scores.get)
    if transliteration_scores[best_translit] >= 2:
        hint_confidence = 0.65 + min(0.2, transliteration_scores[best_translit] * 0.05)
        return LanguageResult(best_translit, f"{LANG_NAMES[best_translit]} (transliterated)", round(hint_confidence, 3), {**scripts, "en": latin_count}, "transliteration")

    if latin_count > 0:
        return LanguageResult("en", LANG_NAMES["en"], 0.78 if code == "en" else 0.6, {**scripts, "en": latin_count}, "langdetect" if code == "en" else "latin")

    return LanguageResult("unknown", LANG_NAMES["unknown"], 0.25, {**scripts, "en": latin_count}, "fallback")
