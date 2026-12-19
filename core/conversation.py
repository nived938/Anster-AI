"""core/conversation.py — short-term rolling turn buffer shared across lanes."""
from __future__ import annotations

import threading
import time
from collections import deque

_MAX_LINE = 1200
_lock = threading.Lock()
_turns: deque[dict] = deque(maxlen=120)


def add(role: str, text: str, lane: str = "voice") -> None:
    cleaned = str(text or "").strip()
    if not cleaned:
        return
    if len(cleaned) > _MAX_LINE:
        cleaned = cleaned[:_MAX_LINE] + "…"
    entry = {"ts": time.time(), "role": str(role or "user"), "text": cleaned, "lane": str(lane or "voice")}
    with _lock:
        if _turns and _turns[-1]["role"] == entry["role"] and _turns[-1]["lane"] == entry["lane"]:
            if time.time() - _turns[-1]["ts"] < 2.0 and len(_turns[-1]["text"]) + len(cleaned) < _MAX_LINE:
                _turns[-1]["text"] += " " + cleaned
                _turns[-1]["ts"] = entry["ts"]
                return
        _turns.append(entry)


def recent(max_turns: int = 20, max_chars: int = 4000) -> list[dict]:
    with _lock:
        items = list(_turns)
    picked: list[dict] = []
    total = 0
    for turn in reversed(items[-max(1, max_turns):]):
        cost = len(turn["text"])
        if picked and total + cost > max_chars:
            break
        picked.append(dict(turn))
        total += cost
    picked.reverse()
    return picked


def recap(since: float = 0.0, max_turns: int = 16) -> str:
    with _lock:
        items = [t for t in _turns if t["ts"] >= since]
    lines = [f"{t['role']}: {t['text']}" for t in items[-max(1, max_turns):]]
    return "\n".join(lines)


def clear() -> None:
    with _lock:
        _turns.clear()
