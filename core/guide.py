"""core/guide.py — structured sections for the in-app User Guide overlay."""
from __future__ import annotations

from core.manual import sections


def guide_sections(product: str = "JARVIS") -> list[dict]:
    return [{"title": title, "body": body} for title, body in sections(product)]
