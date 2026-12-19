"""plugins/visual_panel.py — show_visual tool for tables, charts, checklists, and countdowns."""
from __future__ import annotations

from plugins import _visual_card, _visual_core

PLUGIN = {
    "name": "show_visual",
    "default_enabled": False,
    "label": "Visual Cards & Tables",
    "summary": "Displays structured answers as tables, charts, checklists, or countdowns.",
    "description": "Show a structured visual card (table, chart, checklist, countdown, or note) in the HUD.",
    "job": "see",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "title": {"type": "STRING"},
            "kind": {"type": "STRING", "enum": ["table", "chart", "checklist", "countdown", "note"]},
            "subtitle": {"type": "STRING"},
            "rows": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "One entry per row; cells separated by ' | '."},
            "body": {"type": "STRING"},
        },
        "required": ["title", "kind"],
    },
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        card = _visual_card.build_card(
            p.get("title", ""), p.get("kind", "table"),
            subtitle=p.get("subtitle", ""), rows=p.get("rows") or [], body=p.get("body", ""),
        )
        return _visual_core.present(card, player=player)
    except Exception as e:
        return f"Visual panel error: {e}"
