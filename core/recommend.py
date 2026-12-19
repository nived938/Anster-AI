"""core/recommend.py — recommends useful plugins for the current computer."""
from __future__ import annotations

import platform


def recommended_plugins(available: set[str] | None = None) -> list[str]:
    base = [
        "telegram_remote",
        "visual_panel",
        "live_panels",
        "video_summarizer",
        "document_review",
        "pomodoro",
        "shopping_list",
        "excel_writer",
        "quiz",
    ]
    if platform.system() == "Windows":
        base.insert(1, "screen_agent")
        base.insert(4, "disk_map")
    if available is None:
        return base
    return [name for name in base if name in available]
