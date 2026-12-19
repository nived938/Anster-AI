"""core/plugin_api.py — clean helper API for plugins and user plugins.

    from core.plugin_api import ask
    text = ask("Summarise this: " + notes)
    label = ask("What is in this picture?", images=[png_bytes])
"""
from __future__ import annotations

from core import gemini


def ask(prompt: str, images: list[bytes] | None = None, system: str = "",
        json_mode: bool = False, timeout_s: float = 30.0) -> str:
    """Ask JARVIS's configured model without needing a plugin-local API key.

    Raises RuntimeError if no model answered.
    """
    contents: list = []
    if images:
        from google.genai import types as gtypes
        for img in images:
            if not img:
                continue
            mime = "image/png" if img[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
            contents.append(gtypes.Part.from_bytes(data=bytes(img), mime_type=mime))
    contents.append(str(prompt or ""))
    payload = contents if len(contents) > 1 else contents[0]

    config = None
    cfg_kw: dict = {}
    if system:
        cfg_kw["system_instruction"] = system
    if json_mode:
        cfg_kw["response_mime_type"] = "application/json"
    if cfg_kw:
        try:
            from google.genai import types as gtypes
            config = gtypes.GenerateContentConfig(**cfg_kw)
        except Exception:
            config = None

    resp = gemini.call(
        payload,
        tier=gemini.SMART if images else gemini.FAST,
        config=config,
        timeout_ms=max(2000, int(timeout_s * 1000)),
        vision=bool(images),
    )
    if resp is None:
        raise RuntimeError("No AI model answered.")
    out = (getattr(resp, "text", None) or "").strip()
    if not out:
        raise RuntimeError("The AI model returned an empty answer.")
    return out
