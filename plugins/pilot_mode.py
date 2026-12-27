"""plugins/pilot_mode.py — Activate JARVIS Pilot Mode (Gemini Live screen pilot).

Inspired by walidboulanouar/freefall (open-source OpenAI Skydive alternative):
  * "pilot mode" / "activate pilot mode"  -> starts watching ALL screens live
  * "pilot mode: open Chrome and search X" -> drives the screen step-by-step
  * "stop pilot mode" / "pause" / "resume" -> immediate control
  * "pilot status"                         -> step/frame/goal readout

Follows Mark 60/AGENTS.md: zero Qt imports, run() never raises, player=None safe.
"""
from __future__ import annotations

from core import outcome
from core.pilot_mode import PILOT, PilotConfig

_NS = "pilot_mode"

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "🛩️  PILOT MODE",
    "note": (
        "Live Gemini screen-control mode (freefall / Skydive style). Sees ALL "
        "connected monitors, thinks/searches the web, and verifies every step."
    ),
    "fields": [
        {
            "key": "model",
            "label": "Gemini Live Model (blank = auto fallback ladder)",
            "type": "text",
            "placeholder": "models/gemini-4-live",
        },
        {
            "key": "max_steps",
            "label": "Max actions per Pilot session",
            "type": "choice",
            "options": ["15", "25", "40", "60"],
            "default": "25",
        },
        {
            "key": "max_seconds",
            "label": "Max session duration (seconds)",
            "type": "choice",
            "options": ["90", "180", "300", "600"],
            "default": "180",
        },
        {
            "key": "frame_fps",
            "label": "Screen stream rate (frames/sec, <= 1.0)",
            "type": "choice",
            "options": ["0.5", "1.0"],
            "default": "1.0",
        },
        {
            "key": "coord_space",
            "label": "Coordinate space sent to Gemini Live",
            "type": "choice",
            "options": ["norm1000", "pixels"],
            "default": "norm1000",
        },
        {
            "key": "enable_web_search",
            "label": "Allow Pilot Mode to search the web while thinking",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "show_hud_panel",
            "label": "Show live step readout inside the HUD panel",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "confirm_risky",
            "label": "Ask user before passwords, payments, sending, or deleting",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "show_pilot_cursor",
            "label": "Show Pilot Mode's own glowing mouse pointer overlay",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "detect_user_takeover",
            "label": "Pause & ask to continue if you move mouse or press a key",
            "type": "toggle",
            "default": True,
        },
    ],
}


def _setting(key: str, default):
    try:
        from memory.config_manager import get_plugin_setting
        val = get_plugin_setting(_NS, key, default)
    except Exception:
        return default
    return default if val in (None, "") else val


def _load_cfg() -> PilotConfig:
    def _int(k: str, d: int) -> int:
        try:
            return int(str(_setting(k, str(d))))
        except Exception:
            return d

    def _float(k: str, d: float) -> float:
        try:
            return float(str(_setting(k, str(d))))
        except Exception:
            return d

    return PilotConfig(
        model=str(_setting("model", "") or "").strip(),
        max_steps=_int("max_steps", 25),
        max_seconds=_int("max_seconds", 180),
        frame_fps=_float("frame_fps", 1.0),
        coord_space=str(_setting("coord_space", "norm1000") or "norm1000").strip().lower(),
        enable_web_search=bool(_setting("enable_web_search", True)),
        show_hud_panel=bool(_setting("show_hud_panel", True)),
        confirm_risky=bool(_setting("confirm_risky", True)),
        show_pilot_cursor=bool(_setting("show_pilot_cursor", True)),
        detect_user_takeover=bool(_setting("detect_user_takeover", True)),
    )


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "start").strip().lower()
        goal = str(params.get("goal") or params.get("instruction") or params.get("task") or "").strip()

        if action in ("stop", "cancel", "deactivate", "off", "exit"):
            ok, msg = PILOT.stop()
            return outcome.done("pilot_mode", stopped=True, message=msg) if ok else outcome.done("pilot_mode", stopped=False, message=msg)

        if action in ("pause", "hold"):
            ok, msg = PILOT.pause()
            return outcome.done("pilot_mode", paused=ok, message=msg)

        if action in ("resume", "continue", "unpause"):
            ok, msg = PILOT.resume()
            return outcome.done("pilot_mode", resumed=ok, message=msg)

        if action in ("instruct", "say", "update", "send", "reply"):
            ok, msg = PILOT.instruct(goal)
            return outcome.done("pilot_mode", sent=ok, message=msg) if ok else outcome.failed("pilot_mode", msg)

        if action == "status":
            st = PILOT.status()
            return outcome.done(
                "pilot_mode",
                running=st.running,
                paused=st.paused,
                model=st.model or "none",
                step=f"{st.step}/{st.max_steps}",
                frames=st.frames_sent,
                goal=st.goal or "(none)",
                last=st.last_result or "(none)",
                waiting=st.waiting_question or "",
            )

        # start / activate
        cfg = _load_cfg()
        ok, msg = PILOT.start(goal=goal, player=player, cfg=cfg)
        if not ok:
            return outcome.failed("pilot_mode", msg)
        return (
            f"[PILOT_MODE_STARTED] {msg}. "
            "Tell the user in one short sentence in their own language that Pilot Mode is active "
            "(watching all screens with Gemini Live), then stop and let Pilot Mode narrate its steps."
        )
    except Exception as exc:
        return outcome.failed("pilot_mode", f"pilot_mode error: {exc}")


PLUGIN = {
    "name": "pilot_mode",
    "brief": (
        "Activate JARVIS Pilot Mode (live Gemini vision screen-control agent "
        "like Skydive/Freefall). Watches ALL monitors, searches the web, and "
        "executes verified steps."
    ),
    "description": (
        "ALWAYS call this tool when the user says 'pilot mode', 'activate pilot mode', "
        "'start pilot mode', 'stop pilot mode', 'pause pilot mode', or gives a live "
        "instruction while Pilot Mode is active. "
        "Uses a dedicated Gemini Live model (gemini-4-live with fallback ladder) to "
        "continuously watch ALL connected monitors, think, search the web, and carry "
        "out verified step-by-step actions (click, type, press, scroll, drag, open_app, "
        "focus_app, open_url). "
        "Actions: 'start' (optional 'goal' — omit to enter live watching mode), "
        "'instruct' (send a new goal/answer mid-flight), 'pause', 'resume' (when the user "
        "answers yes/continue after moving their mouse or keyboard), 'status', 'stop' "
        "(when the user says no/stop)."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "start | instruct | pause | resume | status | stop",
            },
            "goal": {
                "type": "STRING",
                "description": "What Pilot Mode should accomplish or the follow-up instruction/reply.",
            },
        },
        "required": ["action"],
    },
    "handler": run,
}
