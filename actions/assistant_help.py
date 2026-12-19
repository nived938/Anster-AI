"""actions/assistant_help.py — JARVIS's own manual + live diagnostics."""
from __future__ import annotations

from core import health_report, manual, suggest
from memory.config_manager import get_assistant_name


def assistant_help(parameters: dict, player=None, **_kw) -> str:
    params = parameters or {}
    topic = str(params.get("topic") or "").strip()
    diagnose = bool(params.get("diagnose", False))
    product = get_assistant_name() or "JARVIS"
    parts = [manual.find(topic, product=product, limit=3)]
    if diagnose:
        parts.append(health_report.report())
    if not topic or "what can" in topic.casefold() or "do" in topic.casefold():
        examples = suggest.suggestions(limit=4)
        if examples:
            parts.append("## Try saying\n" + "\n".join(f"- {e}" for e in examples))
    return "\n\n".join(p for p in parts if p)


TOOL = {
    "name": "assistant_help",
    "description": (
        "Your own manual and live diagnostic check. Call whenever the user asks about YOU — "
        "what you can do, where a setting is, how plugins or phone control work, Remote Mode, "
        "or why something isn't working (pass diagnose=true)."
    ),
    "brief": "Read JARVIS's manual and run live diagnostics.",
    "tier": "core",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "topic": {
                "type": "STRING",
                "description": "What the user asks about (e.g. 'connect phone', 'plugins', 'microphone').",
            },
            "diagnose": {
                "type": "BOOLEAN",
                "description": "True when troubleshooting — appends a live status check.",
            },
        },
    },
    "handler": assistant_help,
}
