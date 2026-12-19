"""actions/call_me.py — schedule or immediately ring the user's paired phone."""
from __future__ import annotations

import threading
import time
from datetime import datetime

from core import notify, reach


def _deliver_ring(title: str, message: str, player=None) -> None:
    sent = reach.ring(title, message)
    if not sent:
        notify.send(title, message or "Scheduled call alert")
        if player is not None:
            try:
                player.write_log(f"CALL ALERT: {title} — {message}")
            except Exception:
                pass


def call_me(parameters: dict, player=None, **_kw) -> str:
    params = parameters or {}
    message = str(params.get("message") or params.get("say") or "Here is the call you asked for.").strip()
    title = str(params.get("title") or "JARVIS").strip()

    delay_s = None
    if params.get("in_seconds") is not None:
        try:
            delay_s = max(0.0, float(params["in_seconds"]))
        except (TypeError, ValueError):
            delay_s = None
    elif params.get("in_minutes") is not None:
        try:
            delay_s = max(0.0, float(params["in_minutes"]) * 60.0)
        except (TypeError, ValueError):
            delay_s = None
    elif params.get("time"):
        t_str = str(params["time"]).strip()
        d_str = str(params.get("date") or datetime.now().strftime("%Y-%m-%d")).strip()
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
            try:
                target = datetime.strptime(f"{d_str} {t_str}", fmt)
                delay_s = max(0.0, (target - datetime.now()).total_seconds())
                break
            except ValueError:
                continue

    if delay_s is None:
        delay_s = 0.0

    if delay_s <= 0.5:
        sent = reach.ring(title, message)
        if sent:
            return f"Ringing your phone now: {message}"
        notify.send(title, message)
        return "No phone channel is connected yet, so I showed a desktop call alert instead."

    def _wait_and_ring() -> None:
        time.sleep(min(delay_s, 86400 * 7))
        _deliver_ring(title, message, player=player)

    threading.Thread(target=_wait_and_ring, name="call-me-timer", daemon=True).start()
    mins = delay_s / 60.0
    when = f"{int(delay_s)} seconds" if delay_s < 120 else f"{mins:.1f} minutes"
    return f"Okay, I will call your phone in {when}: {message}"


TOOL = {
    "name": "call_me",
    "description": (
        "Ring or call the user's connected phone now or after a delay (in_seconds, in_minutes, "
        "or date+time). Use for 'call me in 10 minutes', 'ring my phone now', etc."
    ),
    "brief": "Call/ring the user's paired phone now or at a scheduled time.",
    "tier": "core",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "in_seconds": {"type": "NUMBER", "description": "Delay in seconds."},
            "in_minutes": {"type": "NUMBER", "description": "Delay in minutes."},
            "date": {"type": "STRING", "description": "Optional YYYY-MM-DD date."},
            "time": {"type": "STRING", "description": "Optional HH:MM local time."},
            "message": {"type": "STRING", "description": "What to say when the call connects."},
        },
    },
    "handler": call_me,
}
