"""core/remotelog.py — 90-day metadata-only audit log for phone-initiated actions.

Writes logs/remote_actions.jsonl with {at, tool, step, action, outcome}.
Never records message contents, prompts, or tool arguments.
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

from core.paths import logs_dir

KEEP_DAYS = 90
MAX_LINES = 5000
OUTCOMES = ("ran", "asked", "confirmed", "cancelled", "refused", "not-asked")
_ID_RE = re.compile(r"^[a-zA-Z0-9_.\-]{0,64}$")
_lock = threading.Lock()
_writes = 0


def path() -> Path:
    return logs_dir() / "remote_actions.jsonl"


def _ident(value: str) -> str:
    s = str(value or "").strip()
    return s if _ID_RE.match(s) else re.sub(r"[^a-zA-Z0-9_.\-]", "_", s)[:64]


def _read(p: Path) -> list[dict]:
    if not p.is_file():
        return []
    out: list[dict] = []
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                if isinstance(item, dict) and isinstance(item.get("at"), (int, float)):
                    out.append(item)
            except ValueError:
                continue
    except OSError:
        return []
    return out


def _prune(p: Path, now: float | None = None) -> None:
    cutoff = (time.time() if now is None else now) - KEEP_DAYS * 86400
    items = [it for it in _read(p) if float(it.get("at") or 0) >= cutoff]
    if len(items) > MAX_LINES:
        items = items[-MAX_LINES:]
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items), encoding="utf-8")
        tmp.replace(p)
    except OSError:
        pass


def record(tool: str, action: str = "", outcome: str = "ran", step: str = "") -> None:
    global _writes
    out = outcome if outcome in OUTCOMES else "ran"
    entry: dict = {
        "at": round(time.time(), 1),
        "tool": _ident(tool),
        "action": _ident(action),
        "outcome": out,
    }
    if step:
        entry["step"] = _ident(step)
    p = path()
    with _lock:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            _writes += 1
            if _writes % 50 == 0:
                _prune(p)
        except OSError as e:
            print(f"[RemoteLog] not written: {e}")


def recent(limit: int = 50, now: float | None = None) -> list[dict]:
    cutoff = (time.time() if now is None else now) - KEEP_DAYS * 86400
    with _lock:
        items = [it for it in _read(path()) if float(it.get("at") or 0) >= cutoff]
    items.reverse()
    return items[:max(1, int(limit))]


def prune_now(now: float | None = None) -> None:
    with _lock:
        _prune(path(), now=now)
