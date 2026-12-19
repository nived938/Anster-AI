"""plugins/_visual_core.py — helper dispatching cards to HUD or text fallback."""
from __future__ import annotations

from plugins import _visual_card


def present(card: dict, player=None) -> str:
    text = _visual_card.render_text(card)
    if player is not None:
        if hasattr(player, "show_visual"):
            try:
                player.show_visual(card)
            except Exception:
                pass
        if hasattr(player, "show_content"):
            player.show_content(card.get("title", "VISUAL"), text or "(empty)")
    return f"Showing '{card.get('title', 'VISUAL')}'."
