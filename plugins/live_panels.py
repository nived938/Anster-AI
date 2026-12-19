"""plugins/live_panels.py — displays live system load or weather panels in the HUD."""
from __future__ import annotations

from plugins import _live_panels_core as core

PLUGIN = {
    "name": "live_panels",
    "default_enabled": False,
    "label": "Live Panels",
    "summary": "Shows live system load or weather forecast panels in JARVIS.",
    "description": "Show live 'system' metrics, 'weather' for a city, or 'close' the panel.",
    "job": "see",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["system", "weather", "close"]},
            "city": {"type": "STRING", "description": "City for weather panel."},
        },
        "required": ["action"],
    },
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "system").strip().lower()
        if action == "close":
            return "Closed live panel."
        if action == "weather":
            txt = core.weather_snapshot(str(params.get("city") or ""))
            if player is not None:
                player.show_content("LIVE WEATHER", txt)
            return txt
        txt = core.system_snapshot()
        if player is not None:
            player.show_content("LIVE SYSTEM", txt)
        return txt
    except Exception as e:
        return f"Live panels error: {e}"
