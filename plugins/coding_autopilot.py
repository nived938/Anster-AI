"""plugins/coding_autopilot.py — watches an AI coding app window while you are away."""
from __future__ import annotations

import threading
import time

from plugins import _followup, _snapshot, _window_eyes

PLUGIN = {
    "name": "coding_autopilot",
    "default_enabled": False,
    "label": "Coding Autopilot",
    "summary": "Monitors an AI coding app while you are out and alerts or calls you when it stops or needs approval.",
    "description": (
        "Supervises a coding assistant window while you step away: 'start' begins watching, "
        "'status' reports progress, 'stop' ends watching. Optionally rings your phone when done."
    ),
    "risk": "Reads screenshots of your coding window to detect completion or prompts.",
    "setup": ["Leave the coding window open and visible on screen.", "Enable in Plugin Manager."],
    "job": "more",
    "guarded": True,
    "behavior": "NON_BLOCKING",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["start", "stop", "status"]},
            "max_turns": {"type": "INTEGER", "description": "Max check cycles (default 40)."},
            "call_on_done": {"type": "BOOLEAN", "description": "Ring phone when done or stuck."},
        },
        "required": ["action"],
    },
}

_stop_evt = threading.Event()
_state = {"running": False, "checks": 0, "last": "idle"}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "status").strip().lower()
        if action == "stop":
            _stop_evt.set()
            _state["running"] = False
            return "Coding autopilot stopped."
        if action == "status":
            return f"Coding autopilot running={_state['running']}, checks={_state['checks']}, last={_state['last']}."
        max_turns = max(1, min(120, int(params.get("max_turns") or 40)))
        call_done = bool(params.get("call_on_done", False))
        if _state["running"]:
            return "Coding autopilot is already running."
        _stop_evt.clear()
        _state.update(running=True, checks=0, last="watching")

        def _watch():
            last_h = ""
            stable = 0
            try:
                for i in range(max_turns):
                    if _stop_evt.is_set():
                        break
                    _state["checks"] = i + 1
                    try:
                        jpg, _, _ = _snapshot.capture_jpeg(max_dim=1024, quality=55)
                        h = _window_eyes.image_hash(jpg)
                    except Exception:
                        h = ""
                    if h and h == last_h:
                        stable += 1
                    else:
                        stable = 0
                        last_h = h
                    if stable >= 3:
                        _state["last"] = "idle/finished"
                        _followup.complete("coding_autopilot", "Coding window has settled and may need you.",
                                           call_on_done=call_done, player=player)
                        break
                    _stop_evt.wait(10.0)
            finally:
                _state["running"] = False

        threading.Thread(target=_watch, name="coding-autopilot", daemon=True).start()
        return f"Coding autopilot watching (up to {max_turns} checks)."
    except Exception as e:
        return f"Coding autopilot error: {e}"
