"""core/journal.py — 7-day rolling record of what JARVIS did and when.

Stores metadata only (tool name, brief sanitized params summary, outcome,
source lane, timestamp) in memory/journal.json. Never stores free-text secrets
or raw message bodies.
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path
from typing import Any

from core.paths import memory_dir

KEEP_DAYS = 7
MAX_ENTRIES = 600
_ARGS_MAX = 140
_lock = threading.RLock()
_SECRET_KEY_RE = re.compile(r"(token|secret|password|key|auth|cookie|credential)", re.I)


def _path() -> Path:
    return memory_dir() / "journal.json"


def _clean(value: Any, limit: int = 40) -> str:
    s = re.sub(r"\s+", " ", str(value or "")).strip()
    return s[:limit]


def _brief_args(args: dict | None) -> str:
    if not isinstance(args, dict) or not args:
        return ""
    parts = []
    for k, v in list(args.items())[:8]:
        ks = str(k)
        if _SECRET_KEY_RE.search(ks):
            parts.append(f"{ks}=***")
        elif isinstance(v, (bool, int, float)):
            parts.append(f"{ks}={v}")
        elif isinstance(v, str):
            val = _clean(v, 36)
            if val:
                parts.append(f"{ks}={val}")
        elif isinstance(v, list):
            parts.append(f"{ks}=[{len(v)}]")
    out = ", ".join(parts)
    return out[:_ARGS_MAX]


def _load() -> list[dict]:
    p = _path()
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except (OSError, ValueError):
        return []


def _save(rows: list[dict]) -> None:
    p = _path()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
    except OSError:
        pass


def record(tool: str, args: dict | None = None, outcome: str = "done",
           source: str = "user", note: str = "") -> None:
    """Append one action record and prune entries older than KEEP_DAYS."""
    if not tool:
        return
    now = time.time()
    cutoff = now - KEEP_DAYS * 86400
    entry = {
        "ts": round(now, 1),
        "tool": _clean(tool, 64),
        "args": _brief_args(args),
        "outcome": _clean(outcome, 24) or "done",
        "source": _clean(source, 16) or "user",
    }
    if note:
        entry["note"] = _clean(note, 100)
    with _lock:
        rows = [r for r in _load() if isinstance(r, dict) and float(r.get("ts") or 0) >= cutoff]
        rows.append(entry)
        if len(rows) > MAX_ENTRIES:
            rows = rows[-MAX_ENTRIES:]
        _save(rows)


def entries(query: str = "", since_s: float = 86400, limit: int = 60) -> list[dict]:
    """Return matching entries, oldest first."""
    cutoff = time.time() - max(60.0, min(float(since_s), KEEP_DAYS * 86400.0))
    q = (query or "").strip().casefold()
    with _lock:
        rows = [r for r in _load() if isinstance(r, dict) and float(r.get("ts") or 0) >= cutoff]
    if q:
        rows = [
            r for r in rows
            if q in str(r.get("tool", "")).casefold()
            or q in str(r.get("args", "")).casefold()
            or q in str(r.get("note", "")).casefold()
            or q in str(r.get("outcome", "")).casefold()
        ]
    return rows[-max(1, int(limit)):]


def format_line(entry: dict) -> str:
    ts = float(entry.get("ts") or 0)
    when = time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else "?"
    tool = entry.get("tool", "?")
    args = entry.get("args", "")
    outcome = entry.get("outcome", "done")
    src = entry.get("source", "")
    extra = f" ({args})" if args else ""
    src_tag = f" [{src}]" if src and src != "user" else ""
    return f"{when}  {tool}{extra}{src_tag} -> {outcome}"


def prompt_block(limit: int = 8) -> str:
    rows = entries(since_s=KEEP_DAYS * 86400, limit=limit)
    if not rows:
        return ""
    lines = ["[RECENT ACTIONS]"]
    for r in rows:
        lines.append("- " + format_line(r))
    return "\n".join(lines)


def clear(hours: float | None = None) -> int:
    """Erase all entries (or entries within the last `hours`). Returns count removed."""
    with _lock:
        rows = _load()
        if hours is None:
            removed = len(rows)
            _save([])
            return removed
        cutoff = time.time() - max(0.0, float(hours)) * 3600.0
        kept = [r for r in rows if isinstance(r, dict) and float(r.get("ts") or 0) < cutoff]
        removed = len(rows) - len(kept)
        _save(kept)
        return removed
