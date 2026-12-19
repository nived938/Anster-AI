"""core/reach.py — routes proactive alerts & phone ring events to active channels."""
from __future__ import annotations

import threading
from typing import Callable

_lock = threading.Lock()
_ring_cb: Callable[[str, str], bool] | None = None
_tell_cb: Callable[[str], bool] | None = None


def bind(tell: Callable[[str], bool] | None = None,
         ring: Callable[[str, str], bool] | None = None) -> None:
    global _tell_cb, _ring_cb
    with _lock:
        if tell is not None:
            _tell_cb = tell
        if ring is not None:
            _ring_cb = ring


def unbind() -> None:
    global _tell_cb, _ring_cb
    with _lock:
        _tell_cb = None
        _ring_cb = None


def tell(message: str) -> bool:
    with _lock:
        cb = _tell_cb
    if cb is None:
        return False
    try:
        return bool(cb(str(message)))
    except Exception:
        return False


def ring(title: str, message: str = "") -> bool:
    with _lock:
        cb = _ring_cb
    if cb is None:
        return tell(f"CALL: {title}\n{message}".strip())
    try:
        return bool(cb(str(title), str(message)))
    except Exception:
        return False


def ring_of(fields: dict | None) -> dict:
    f = fields if isinstance(fields, dict) else {}
    return {
        "ring": bool(f.get("ring", False)),
        "title": str(f.get("title") or "JARVIS")[:80],
        "message": str(f.get("message") or "")[:300],
    }
