"""core/followup.py — remembers chained post-job actions across async tasks."""
from __future__ import annotations

import threading
import time

_TTL_SECONDS = 3600.0
_lock = threading.Lock()
_pending: dict[str, dict] = {}


def _drop_old() -> None:
    now = time.monotonic()
    stale = [k for k, v in _pending.items() if now - v.get("at", 0.0) > _TTL_SECONDS]
    for k in stale:
        _pending.pop(k, None)


def register(job_id: str, instruction: str, chat=None, approved: bool = False) -> None:
    text = str(instruction or "").strip()
    if not job_id or not text:
        return
    with _lock:
        _drop_old()
        _pending[str(job_id)] = {
            "instruction": text,
            "chat": chat,
            "approved": bool(approved),
            "at": time.monotonic(),
        }


def pop(job_id: str) -> dict | None:
    with _lock:
        _drop_old()
        return _pending.pop(str(job_id), None)


def peek(job_id: str) -> dict | None:
    with _lock:
        _drop_old()
        item = _pending.get(str(job_id))
        return dict(item) if item else None


def clear() -> None:
    with _lock:
        _pending.clear()
