"""providers/_speakable.py — cleans markdown, URLs, symbols, and dates for TTS."""
from __future__ import annotations

import re

from providers._numbers import normalize_numbers

_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.I)
_CODE_FENCE_RE = re.compile(r"```.*?```", re.S)
_INLINE_CODE_RE = re.compile(r"`([^`]+)`")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_BULLET_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+", re.M)
_HEADER_RE = re.compile(r"^\s*#{1,6}\s+", re.M)
_ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
_MONTHS = (
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


def _spoken_date(m: re.Match) -> str:
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if 1 <= mo <= 12 and 1 <= d <= 31:
        return f"{_MONTHS[mo]} {d}, {y}"
    return m.group(0)


def speakable(text: str, language: str = "en") -> str:
    """Turn written markdown/URLs/dates into natural spoken sentences."""
    s = str(text or "")
    s = _CODE_FENCE_RE.sub(" ", s)
    s = _MD_LINK_RE.sub(r"\1", s)
    s = _URL_RE.sub("link", s)
    s = _INLINE_CODE_RE.sub(r"\1", s)
    s = _HEADER_RE.sub("", s)
    s = _BULLET_RE.sub("", s)
    s = s.replace("**", "").replace("__", "").replace("*", "")
    s = _ISO_DATE_RE.sub(_spoken_date, s)
    if (language or "en").lower().startswith("en"):
        s = normalize_numbers(s)
    s = re.sub(r"\s*\n+\s*", ". ", s)
    s = re.sub(r"\.\s*\.", ".", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s
