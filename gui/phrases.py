"""gui/phrases.py — concise phrase helper for Mark 60 settings overlays."""
from __future__ import annotations

from core.i18n import t


def phrase(key: str, default: str = "", **values) -> str:
    val = t(key, **values)
    return default if val == key and default else val
