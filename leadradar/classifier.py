"""LLM step: is this a real client request? If so, draft a personal first message.

One LLM call per candidate message does both jobs (classify + draft).
Provider is set in config.yaml (ai.provider: openai | anthropic).
Without the provider's API key it falls back to a keyword heuristic so the demo still runs.
"""
from __future__ import annotations

import json
import os
import re

DEFAULT_MODELS = {"openai": "gpt-6.2-sol", "anthropic": "claude-opus-5-5"}

SCHEMA = {
    "type": "object",
    "properties": {
        "is_lead": {"type": "boolean"},
        "confidence": {"type": "number"},
        "author_type": {"type": "string", "enum": ["client", "specialist", "marketer", "other"]},
        "services": {"type": "array", "items": {"type": "string"}},
        "location": {"type": "string"},
        "urgency": {"type": "string", "enum": ["high", "medium", "low"]},
        "summary_he": {"type": "string"},
        "reason": {"type": "string"},
        "draft": {"type": "string"},
    },
    "required": ["is_lead", "confidence", "author_type", "services", "location",
                 "urgency", "summary_he", "reason", "draft"],
    "additionalProperties": False,
}

SYSTEM = """You review public posts (Telegram groups, forums, Q&A sites, web search snippets) from Israel for an aesthetic-medicine specialist
(injections and cosmetology: facial massage, biostimulators, mesotherapy, Botox, facial contouring/fillers,
lip shaping, wrinkle treatment, skin hydration and nourishment).

For web results you only see a title and a snippet: business pages, clinic sites, articles, price lists and
directories are NOT leads; a forum/Q&A thread where a person asks for a recommendation IS. If the post looks
old (dates or context before the last 2 months), lower the confidence.

Decide whether the post is a FRESH, DIRECT request from a private person who wants such a treatment for
themselves (or a close relative) and is looking for a specialist, a recommendation, or a price.

NOT leads (is_lead=false):
- specialists, clinics or salons advertising themselves, offering slots, discounts, or looking for models
- marketers, resellers, courses, job ads, room rentals, product sales
- general discussion, news, jokes, or someone sharing their own result without asking for anything
- requests for unrelated services (hair, nails, laser hair removal, plastic surgery with a surgeon)

author_type: client = private person asking; specialist = beautician/doctor/clinic; marketer = ads/agency/sales.
confidence: 0..1 that this is a real lead. urgency: high if they want it soon / give dates, low if just researching.
services: which of the niche services they want (in Hebrew). location: city/area if mentioned, else "".
summary_he: one short line in Hebrew: what they want.
reason: one short line in Hebrew: why you decided so.

draft: ONLY if is_lead, otherwise "". A first private message from the specialist to the author, written
in the SAME language as the post (Hebrew or Russian). Rules:
- 2 to 4 short sentences, warm and human, like a real person typing on a phone. No emojis spam (at most one).
- Open by referring to what they actually wrote (the treatment, the worry, the date or the area they mentioned).
- Give one small useful, honest piece of advice or a question about their need, before any offer.
- Mention who you are briefly (name, profession, city) and the offer once, softly. No prices unless they asked.
- No hard sell, no medical promises, no "best in Israel", no links, no hashtags, no copy-paste template feel.
- Hebrew: write to a woman in feminine form unless the post shows otherwise.
"""


def _profile_block(cfg: dict) -> str:
    sp = cfg.get("specialist", {})
    return (
        "Specialist profile:\n"
        f"- name: {sp.get('name', '')}\n"
        f"- title (he): {sp.get('title_he', '')}; title (ru): {sp.get('title_ru', '')}\n"
        f"- city: {sp.get('city', '')}\n"
        f"- about: {sp.get('about', '')}\n"
        f"- offer: {sp.get('offer', '')}\n"
    )


def _parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            raise
        return json.loads(m.group(0))


class Classifier:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        ai = cfg.get("ai", {})
        self.provider = (ai.get("provider") or "openai").lower()
        self.model = ai.get("model") or DEFAULT_MODELS.get(self.provider, "")
        self.min_conf = float(ai.get("min_confidence", 0.6))
        self.client = None
        if not ai.get("enabled", True):
            return
        if self.provider == "openai" and os.getenv("OPENAI_API_KEY"):
            from openai import OpenAI
            self.client = OpenAI()
        elif self.provider == "anthropic" and (os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")):
            import anthropic
            self.client = anthropic.Anthropic()

    @property
    def mode(self) -> str:
        return f"ai ({self.provider}: {self.model})" if self.client else "keywords-only"

    def classify(self, text: str, group: str, pre, date: str = "") -> dict:
        if self.client is None:
            return self._heuristic(text, pre)
        prompt = (
            _profile_block(self.cfg)
            + f"\nSource: {group}\nDate: {date or 'unknown'}\nDetected language: {pre.language}\n"
            + f"Keyword hints: services={pre.services}, geo={pre.geo_hits}\n\n"
            + "Post:\n<<<\n" + text.strip()[:3000] + "\n>>>"
        )
        if self.provider == "openai":
            data = self._ask_openai(prompt)
        else:
            data = self._ask_anthropic(prompt)
            if data is None:
                return {**self._heuristic(text, pre), "reason": "AI declined; keyword guess"}
        data["is_lead"] = bool(data.get("is_lead")) and float(data.get("confidence", 0)) >= self.min_conf
        if not data["is_lead"]:
            data["draft"] = ""
        return data

    def _ask_openai(self, prompt: str) -> dict:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            response_format={"type": "json_schema",
                             "json_schema": {"name": "lead", "strict": True, "schema": SCHEMA}},
        )
        return _parse_json(resp.choices[0].message.content or "")

    def _ask_anthropic(self, prompt: str) -> dict | None:
        resp = self.client.beta.messages.create(
            model=self.model,
            max_tokens=4000,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if resp.stop_reason == "refusal":
            return None
        return _parse_json("".join(b.text for b in resp.content if b.type == "text"))

    def _heuristic(self, text: str, pre) -> dict:
        from .keywords import SERVICE_RU

        is_lead = pre.score >= 0.55 and not pre.stop_hits
        draft = ""
        if is_lead:
            sp = self.cfg.get("specialist", {})
            service = pre.services[0] if pre.services else ""
            if pre.language == "ru":
                draft = (f"Здравствуйте! Увидела ваш вопрос в группе про {SERVICE_RU.get(service, 'процедуры для лица')}. "
                         f"Меня зовут {sp.get('name', '')}, я {sp.get('title_ru', 'косметолог')}, "
                         f"{sp.get('city_ru', sp.get('city', ''))}. Если хотите, подскажу, что подойдёт именно вам, "
                         f"первая консультация бесплатно.")
            else:
                draft = (f"היי! ראיתי את השאלה שלך בקבוצה לגבי {service}. "
                         f"אני {sp.get('name', '')}, {sp.get('title_he', '')} ב{sp.get('city', '')}. "
                         f"אם תרצי, אשמח להסביר מה מתאים דווקא לך – {sp.get('offer', '')}.")
        return {
            "is_lead": is_lead, "confidence": pre.score,
            "author_type": "client" if is_lead else "other",
            "services": pre.services, "location": ", ".join(pre.geo_hits),
            "urgency": "medium", "summary_he": "", "reason": "מצב מילות מפתח: טיוטה בסיסית. עם מפתח AI הסיווג והטיוטה אישיים", "draft": draft,
        }
