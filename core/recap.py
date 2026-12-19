"""core/recap.py — weekly usage summary generated from core/journal.py."""
from __future__ import annotations

import time
from collections import Counter

from core import journal
from memory.config_manager import get_recap_last, save_recap_last

_WEEK_S = 7 * 86400


def due(now: float | None = None) -> bool:
    t = time.time() if now is None else now
    last = get_recap_last()
    return (t - last) >= _WEEK_S


def facts(available: set[str] | None = None, now: float | None = None) -> dict:
    rows = journal.entries(since_s=_WEEK_S, limit=600)
    tools = Counter(r.get("tool", "") for r in rows if r.get("tool"))
    done = sum(1 for r in rows if r.get("outcome") in ("done", "ran", "ok"))
    failed = sum(1 for r in rows if r.get("outcome") in ("failed", "error"))
    phone = sum(1 for r in rows if r.get("source") == "phone")
    routines = sum(1 for r in rows if r.get("source") == "routine")
    top = tools.most_common(3)
    unused = sorted((available or set()) - set(tools.keys()))
    return {
        "total": len(rows),
        "done": done,
        "failed": failed,
        "phone": phone,
        "routines": routines,
        "top": top,
        "suggest": unused[0] if unused else "",
    }


def summary_text(data: dict) -> str:
    if not data.get("total"):
        return "No recorded actions in the past week yet."
    top_str = ", ".join(f"{name} ({n}x)" for name, n in data.get("top", []))
    parts = [f"This week I ran {data['done']} completed action(s) ({data['total']} total)."]
    if top_str:
        parts.append(f"Most used: {top_str}.")
    if data.get("phone"):
        parts.append(f"{data['phone']} came from your phone.")
    if data.get("routines"):
        parts.append(f"{data['routines']} ran from routines.")
    if data.get("failed"):
        parts.append(f"{data['failed']} did not succeed.")
    if data.get("suggest"):
        parts.append(f"Enabled and untried this week: {data['suggest']}.")
    return " ".join(parts)


def mark_said(now: float | None = None) -> None:
    save_recap_last(time.time() if now is None else now)
