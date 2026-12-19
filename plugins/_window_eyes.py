"""plugins/_window_eyes.py — detects window title/frame changes for waiting screen jobs."""
from __future__ import annotations

import hashlib


def active_title() -> str:
    try:
        import pygetwindow as gw
        w = gw.getActiveWindow()
        return str(w.title or "").strip() if w else ""
    except Exception:
        return ""


def image_hash(jpeg: bytes) -> str:
    return hashlib.sha256(jpeg[:8192] + jpeg[-4096:]).hexdigest()[:16] if jpeg else ""


def is_locked() -> bool:
    try:
        import ctypes
        return ctypes.windll.user32.GetForegroundWindow() == 0
    except Exception:
        return False
