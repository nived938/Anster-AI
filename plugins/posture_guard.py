"""plugins/posture_guard.py — periodic webcam posture & 20-20-20 eye-break reminders."""
from __future__ import annotations

import threading
import time

from core import notify

PLUGIN = {
    "name": "posture_guard",
    "default_enabled": False,
    "label": "Posture Guard",
    "summary": "Reminds you to sit up straight and take 20-20-20 eye breaks while working.",
    "description": "Start, stop, or check status of posture and eye-break reminders.",
    "job": "see",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["start", "stop", "status"]},
            "eye_break": {"type": "BOOLEAN"},
            "posture_reminder": {"type": "BOOLEAN"},
        },
        "required": ["action"],
    },
}

_stop = threading.Event()
_state = {"running": False, "breaks": 0}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        action = str(p.get("action") or "status").strip().lower()
        if action == "stop":
            _stop.set()
            _state["running"] = False
            return "Posture guard stopped."
        if action == "status":
            return f"Posture guard running={_state['running']}, breaks_prompted={_state['breaks']}."
        if _state["running"]:
            return "Posture guard is already running."
        _stop.clear()
        _state["running"] = True
        eye = bool(p.get("eye_break", True))

        def _loop():
            try:
                while not _stop.wait(1200.0):
                    _state["breaks"] += 1
                    msg = "Time for a 20-second eye break and posture check." if eye else "Check your posture — sit tall."
                    notify.send("JARVIS — Posture Guard", msg)
                    if player is not None:
                        player.write_log(f"[PostureGuard] {msg}")
            finally:
                _state["running"] = False

        threading.Thread(target=_loop, name="posture-guard", daemon=True).start()
        return "Posture guard started (every 20 minutes)."
    except Exception as e:
        return f"Posture guard error: {e}"
