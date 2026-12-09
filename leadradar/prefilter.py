"""Cheap keyword pre-filter: decides which messages are worth an LLM call."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import keywords as kw

_HEB = re.compile(r"[֐-׿]")
_CYR = re.compile(r"[Ѐ-ӿ]")
_LAT = re.compile(r"[A-Za-z]")
_SPACES = re.compile(r"\s+")


def normalize(text: str) -> str:
    text = text.lower().replace("ё", "е").replace("’", "'").replace("`", "'")
    return _SPACES.sub(" ", text) + " "  # trailing space lets "губ " match at the end


def detect_language(text: str) -> str:
    he, ru, en = len(_HEB.findall(text)), len(_CYR.findall(text)), len(_LAT.findall(text))
    best = max(("he", he), ("ru", ru), ("en", en), key=lambda p: p[1])
    return best[0] if best[1] else "unknown"


def _hits(norm: str, words: list[str]) -> list[str]:
    return [w for w in words if w.lower() in norm]


@dataclass
class PreResult:
    passed: bool
    language: str
    services: list[str] = field(default_factory=list)
    intent_hits: list[str] = field(default_factory=list)
    stop_hits: list[str] = field(default_factory=list)
    geo_hits: list[str] = field(default_factory=list)
    score: float = 0.0
    reason: str = ""


def check(text: str, cfg: dict, require_intent: bool = True) -> PreResult:
    norm = normalize(text)
    lang = detect_language(text)
    res = PreResult(passed=False, language=lang)

    langs = cfg.get("languages") or []
    if langs and lang not in langs:
        res.reason = f"language {lang} not in {langs}"
        return res

    min_chars = cfg.get("scan", {}).get("min_chars", 15)
    if len(text.strip()) < min_chars:
        res.reason = "too short"
        return res

    res.services = [s for s, words in kw.SERVICES.items() if _hits(norm, words)]
    res.intent_hits = _hits(norm, kw.INTENT)
    res.stop_hits = _hits(norm, kw.STOP)
    res.geo_hits = _hits(norm, cfg.get("geo") or [])
    has_question = "?" in text

    if not res.services:
        res.reason = "no service keyword"
        return res
    if require_intent and not (res.intent_hits or has_question):
        res.reason = "no request intent"
        return res
    if res.stop_hits and not res.intent_hits and require_intent:
        res.reason = f"stop words: {', '.join(res.stop_hits[:3])}"
        return res
    if len(text) > 1200 and res.stop_hits:
        res.reason = "long promo-like post"
        return res

    score = 0.4 + 0.15 * min(len(res.intent_hits), 2) + (0.1 if has_question else 0)
    score += 0.15 if res.geo_hits else 0
    score -= 0.2 if res.stop_hits else 0
    res.score = round(max(0.0, min(score, 1.0)), 2)
    res.passed = True
    res.reason = "keywords + intent"
    return res
