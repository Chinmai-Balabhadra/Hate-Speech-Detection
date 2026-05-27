"""Lightweight root wrapper for the new language detection module."""

from __future__ import annotations

from utils.language import detect_language, LanguageResult

__all__ = ["detect_language", "LanguageResult"]
