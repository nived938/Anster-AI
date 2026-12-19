"""core/missed_call.py — catches replies that deny a capability that exists
or state unsourced numbers without tool output."""
from __future__ import annotations

import re

_REFUSAL_RE = re.compile(
    r"\b(i can'?t|i cannot|i am unable to|i don'?t have access|i don'?t have the ability|"
    r"i'?m not able to|no tool for|cannot do that)\b",
    re.I,
)
_FIGURE_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:%|°[CF]|USD|EUR|GBP|TL|\$|€|£)?\b")


def refused_tool(answer: str, tool_names: set[str]) -> str | None:
    """Return a matching tool name if the assistant falsely claimed it couldn't act."""
    text = str(answer or "")
    if not _REFUSAL_RE.search(text):
        return None
    low = text.casefold()
    hints = {
        "quit": "shutdown_jarvis",
        "close yourself": "shutdown_jarvis",
        "shut down": "computer_settings",
        "screenshot": "screen_process",
        "reminder": "reminder",
        "time in": "world_time",
        "what time": "world_time",
        "weather": "weather_report",
    }
    for phrase, tool in hints.items():
        if phrase in low and tool in tool_names:
            return tool
    return None


def _figure_keys(text: str) -> set[str]:
    out = set()
    for m in _FIGURE_RE.finditer(str(text or "")):
        raw = re.sub(r"[^0-9.,]", "", m.group(0)).replace(",", "")
        if raw and len(raw) >= 2:
            out.add(raw)
    return out


def has_unsourced_figures(answer: str, sources: list[str]) -> bool:
    """True when `answer` introduces multi-digit figures not found in any source."""
    mine = _figure_keys(answer)
    if not mine:
        return False
    known: set[str] = set()
    for src in sources or ():
        known.update(_figure_keys(src))
    return not mine.issubset(known)


def is_short(text: str, max_words: int = 2) -> bool:
    words = [w for w in re.split(r"\s+", str(text or "").strip()) if any(c.isalpha() for c in w)]
    return 0 < len(words) <= max_words
