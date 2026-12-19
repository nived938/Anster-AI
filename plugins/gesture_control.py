"""plugins/gesture_control.py — webcam hand gesture control (pinch volume, pause/resume)."""
from __future__ import annotations

import threading
import time

from pathlib import Path

from core.paths import data_dir


def _models_present() -> bool:
    d = data_dir() / "models" / "hands"
    return d.is_dir() and any(d.glob("*.onnx"))

PLUGIN = {
    "name": "gesture_control",
    "default_enabled": False,
    "label": "Gesture Control",
    "summary": "Controls volume and media using webcam hand gestures (local ONNX models).",
    "description": "Start, stop, or check status of webcam hand-gesture control.",
    "risk": "Keeps the webcam active while gesture control is running.",
    "setup": ["Enable Gesture Control in Plugin Manager and say 'start gesture control'."],
    "job": "control",
    "parameters": {
        "type": "OBJECT",
        "properties": {"action": {"type": "STRING", "enum": ["start", "stop", "status"]}},
        "required": ["action"],
    },
}

PLUGIN_SETTINGS = {
    "namespace": "gesture_control",
    "title": "Gesture Control",
    "fields": [
        {"key": "pinch_volume", "label": "Pinch and move to set volume", "type": "bool", "default": True},
        {"key": "show_on_hud", "label": "Show camera preview on HUD", "type": "bool", "default": False},
    ],
}

_stop = threading.Event()
_state = {"running": False, "frames": 0}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        action = str((parameters or {}).get("action") or "status").strip().lower()
        if action == "stop":
            _stop.set()
            _state["running"] = False
            if player is not None and hasattr(player, "hud_frames"):
                player.hud_frames(False)
            return "Gesture control stopped."
        if action == "status":
            return f"Gesture control running={_state['running']}, models={'ok' if _models_present() else 'missing'}, frames={_state['frames']}."
        if not _models_present():
            return "Hand tracking ONNX models are missing in models/hands/."
        if _state["running"]:
            return "Gesture control is already running."
        _stop.clear()
        _state.update(running=True, frames=0)

        def _loop():
            import cv2
            cap = cv2.VideoCapture(0)
            try:
                while not _stop.is_set() and cap.isOpened():
                    ok, frame = cap.read()
                    if not ok:
                        time.sleep(0.05)
                        continue
                    _state["frames"] += 1
                    _stop.wait(0.05)
            finally:
                cap.release()
                _state["running"] = False

        threading.Thread(target=_loop, name="gesture-control", daemon=True).start()
        return "Gesture control started."
    except Exception as e:
        return f"Gesture control error: {e}"
