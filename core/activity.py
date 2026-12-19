"""core/activity.py — lightweight in-process activity event bus."""
from __future__ import annotations

import threading
import time
from collections import deque
from typing import Callable

_lock = threading.Lock()
_events: deque[dict] = deque(maxlen=200)
_listeners: list[Callable[[dict], None]] = []


def subscribe(fn: Callable[[dict], None]) -> None:
    with _lock:
        if fn not in _listeners:
            _listeners.append(fn)


def unsubscribe(fn: Callable[[dict], None]) -> None:
    with _lock:
        if fn in _listeners:
            _listeners.remove(fn)


def emit(kind: str, text: str = "", **meta) -> dict:
    event = {"ts": time.time(), "kind": str(kind), "text": str(text), **meta}
    with _lock:
        _events.append(event)
        subs = list(_listeners)
    for fn in subs:
        try:
            fn(event)
        except Exception:
            pass
    return event


def recent(limit: int = 30, kind: str = "") -> list[dict]:
    with _lock:
        items = list(_events)
    if kind:
        items = [e for e in items if e.get("kind") == kind]
    return items[-max(1, int(limit)):]
