"""core/suggest.py — contextual example prompts derived from enabled plugins & time."""
from __future__ import annotations

import datetime


def suggestions(enabled_plugins: set[str] | None = None, limit: int = 5) -> list[str]:
    en = enabled_plugins or set()
    hour = datetime.datetime.now().hour
    out: list[str] = []
    if hour < 11:
        out.append("Give me today's morning brief and weather")
    elif hour >= 18:
        out.append("What did we do today?")
    else:
        out.append("What's on my screen right now?")
    if "pomodoro" in en:
        out.append("Start a 25-minute focus timer")
    if "shopping_list" in en:
        out.append("Show my shopping list")
    if "telegram_remote" in en:
        out.append("Check the phone link status")
    if "video_summarizer" in en:
        out.append("Summarise the video I'm watching")
    if "planet_watch" in en:
        out.append("Where is the ISS right now?")
    if "visual_panel" in en or "show_visual" in en:
        out.append("Compare the three biggest cities in the world as a table")
    out.extend([
        "What time is it in Tokyo?",
        "Remind me in 10 minutes to stretch",
        "Check system status",
    ])
    seen: list[str] = []
    for item in out:
        if item not in seen:
            seen.append(item)
        if len(seen) >= limit:
            break
    return seen
