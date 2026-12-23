"""Assignment 2: frustration level and a one-line summary for each new support ticket.

The n8n workflow asks the local model for both. When the model output is missing or
invalid, the server falls back to this keyword heuristic, so a ticket always has them.
"""

import re

HIGH = re.compile(r"\b(now|immediately|unacceptable|ridiculous|worst|angry|furious|scam)\b|!{2,}", re.I)
MEDIUM = re.compile(r"\b(again|still|disappointed|annoyed|frustrat\w*|waiting|complain\w*)\b", re.I)
LEVELS = {"low", "medium", "high"}


def frustration(message: str) -> str:
    if HIGH.search(message or "") or (message or "").isupper() and len(message) > 8:
        return "high"
    if MEDIUM.search(message or ""):
        return "medium"
    return "low"


def summary(message: str, limit: int = 120) -> str:
    text = " ".join((message or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def clean(level: str | None, text: str | None, message: str) -> tuple[str, str]:
    lvl = (level or "").strip().lower()
    if lvl not in LEVELS:
        lvl = frustration(message)
    summ = (text or "").strip() or summary(message)
    return lvl, summ[:200]
