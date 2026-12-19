"""providers/_numbers.py — readable number/time verbalization for TTS."""
from __future__ import annotations

import re

_TIME_RE = re.compile(r"(?<![\d:.,])([01]?\d|2[0-4]):([0-5]\d)(?![\d:])")
_DECIMAL_RE = re.compile(r"(?<![\d.,])(\d+)[.,](\d+)(?![\d.,]\d)")
_GROUPED_RE = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d.,]\d)")


def spell_times(text: str) -> str:
    def _rep(m: re.Match) -> str:
        h, mn = int(m.group(1)), int(m.group(2))
        if mn == 0:
            return f"{h} o'clock"
        return f"{h} oh {mn}" if mn < 10 else f"{h} {mn}"
    return _TIME_RE.sub(_rep, text)


def normalize_numbers(text: str) -> str:
    s = _GROUPED_RE.sub(lambda m: m.group(0).replace(",", ""), str(text or ""))
    s = spell_times(s)
    return _DECIMAL_RE.sub(lambda m: f"{m.group(1)} point {' '.join(m.group(2))}", s)
