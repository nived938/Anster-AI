"""core/first_steps.py — tracks first-time try-it items completed for real."""
from __future__ import annotations

import threading
import time

from memory.config_manager import get_first_steps, save_first_steps

_lock = threading.Lock()

ITEMS: list[dict] = [
    {"id": "open_app", "job": "control", "title": "Open an app", "say": "Open Notepad"},
    {"id": "volume", "job": "control", "title": "Adjust volume", "say": "Turn the volume down a little"},
    {"id": "reminder", "job": "day", "title": "Set a reminder", "say": "Remind me in 10 minutes to stretch"},
    {"id": "screen", "job": "see", "title": "Look at your screen", "say": "What's on my screen right now?"},
    {"id": "time", "job": "day", "title": "Check world time", "say": "What time is it in Tokyo?"},
    {"id": "phone", "job": "day", "title": "Connect your phone", "say": "Open Phone setup"},
]


def state() -> dict:
    with _lock:
        raw = get_first_steps()
        done = raw.get("done") if isinstance(raw.get("done"), dict) else {}
        return {"done": dict(done), "dismissed": bool(raw.get("dismissed", False))}


def mark_done(item_id: str) -> None:
    if not item_id:
        return
    with _lock:
        cur = get_first_steps()
        done = dict(cur.get("done") or {})
        if item_id not in done:
            done[item_id] = round(time.time(), 1)
            cur["done"] = done
            save_first_steps(cur)


def mark_tool(tool_name: str, outcome: str = "done") -> None:
    if outcome not in ("done", "ran", "ok"):
        return
    mapping = {
        "open_app": "open_app",
        "window_control": "open_app",
        "computer_settings": "volume",
        "reminder": "reminder",
        "screen_process": "screen",
        "world_time": "time",
        "telegram_remote": "phone",
    }
    item = mapping.get(tool_name)
    if item:
        mark_done(item)


def progress() -> tuple[int, int]:
    done = state()["done"]
    return sum(1 for it in ITEMS if it["id"] in done), len(ITEMS)


def reset() -> None:
    with _lock:
        save_first_steps({"done": {}, "dismissed": False})


def items() -> list[dict]:
    done = state()["done"]
    return [{**it, "done": it["id"] in done} for it in ITEMS]
