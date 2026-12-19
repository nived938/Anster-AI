"""core/manual.py — loads and searches JARVIS's own manual (manual/en.md)."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from core.paths import resource


@lru_cache(maxsize=4)
def manual_text(product: str = "JARVIS") -> str:
    p = resource("manual", "en.md")
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError:
        return ""
    return raw.replace("{product}", product or "JARVIS")


def sections(product: str = "JARVIS") -> list[tuple[str, str]]:
    text = manual_text(product)
    out: list[tuple[str, str]] = []
    cur_title = ""
    cur_lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if cur_title:
                out.append((cur_title, "\n".join(cur_lines).strip()))
            cur_title = line[3:].strip()
            cur_lines = []
        elif cur_title:
            cur_lines.append(line)
    if cur_title:
        out.append((cur_title, "\n".join(cur_lines).strip()))
    return out


def find(topic: str, product: str = "JARVIS", limit: int = 3) -> str:
    secs = sections(product)
    if not secs:
        return "The manual file (manual/en.md) is missing."
    words = [w for w in re.split(r"\W+", (topic or "").casefold()) if len(w) >= 2]
    if not words:
        return "\n\n".join(f"## {t}\n{b}" for t, b in secs[:limit])
    scored = []
    for title, body in secs:
        tl = title.casefold()
        bl = body.casefold()
        score = sum((4 if w in tl else 0) + bl.count(w) for w in words)
        if score > 0:
            scored.append((score, title, body))
    scored.sort(key=lambda x: x[0], reverse=True)
    picked = [(t, b) for _, t, b in scored[:limit]] or secs[:2]
    return "\n\n".join(f"## {t}\n{b}" for t, b in picked)
