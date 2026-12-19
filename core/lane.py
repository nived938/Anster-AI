"""core/lane.py — tracks which channel originated the current turn."""
from __future__ import annotations

import threading
from contextlib import contextmanager

_local = threading.local()
VALID = ("voice", "text", "phone", "routine", "task")


def current() -> str:
    val = getattr(_local, "lane", "voice")
    return val if val in VALID else "voice"


@contextmanager
def use(lane: str):
    prev = getattr(_local, "lane", "voice")
    _local.lane = lane if lane in VALID else "voice"
    try:
        yield _local.lane
    finally:
        _local.lane = prev


def is_phone() -> bool:
    return current() == "phone"


def is_silent_pc() -> bool:
    """True when the reply belongs to the phone and the PC should stay quiet."""
    if not is_phone():
        return False
    try:
        from memory.config_manager import get_remote_mode
        return not get_remote_mode().get("speak_phone_answers", False)
    except Exception:
        return True
