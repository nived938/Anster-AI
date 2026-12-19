"""core/tool_budget.py — keeps tool declarations compact for model limits.

With 40+ plugins, sending every full description inline can overwhelm smaller
or local models. `split()` keeps core tools inline and summarizes extra ones
into a single `use_feature` routing catalog while retaining full schemas for
resolution on demand.
"""
from __future__ import annotations

import re

MAX_INLINE_DEFAULT = 38


def one_line(text: str, limit: int = 110) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0]
    return (cut or s[:limit]) + "…"


def compact_decl(decl: dict) -> dict:
    """Return a shortened declaration using `brief` when present."""
    brief = str(decl.get("brief") or "").strip() or one_line(decl.get("description", ""), 140)
    out = dict(decl)
    out["description"] = brief
    return out


def split(decls: list[dict], max_inline: int = MAX_INLINE_DEFAULT) -> tuple[list[dict], list[dict]]:
    """Partition declarations into (inline, deferred) preserving `tier=='core'`."""
    if len(decls) <= max_inline:
        return list(decls), []
    core = [d for d in decls if str(d.get("tier") or "").lower() == "core"]
    rest = [d for d in decls if str(d.get("tier") or "").lower() != "core"]
    inline = core[:max_inline]
    room = max(0, max_inline - len(inline))
    inline.extend(rest[:room])
    deferred = core[max_inline:] + rest[room:]
    return inline, deferred


def catalog_text(deferred: list[dict]) -> str:
    if not deferred:
        return ""
    lines = ["Additional available features (call use_feature(name, request) to invoke):"]
    for d in deferred:
        name = d.get("name", "")
        desc = str(d.get("brief") or "").strip() or one_line(d.get("description", ""), 90)
        lines.append(f"- {name}: {desc}")
    return "\n".join(lines)
