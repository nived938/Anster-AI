"""providers/llm_gemini.py — Gemini REST LLM provider for the local pipeline."""
from __future__ import annotations

from core import gemini
from providers.base import Field

PROVIDER = {
    "id": "gemini_rest",
    "kind": "llm",
    "label": "Gemini (REST)",
    "hint": "Use Gemini text models inside the modular pipeline.",
    "needs": (
        Field("model", "Model", default="gemini-2.5-flash", hint="e.g. gemini-2.5-flash"),
    ),
    "caps": {"tools": False},
    "factory": lambda cfg=None: GeminiLLM(cfg),
}


def available() -> bool:
    return bool(gemini.api_key())


class GeminiLLM:
    def __init__(self, cfg: dict | None = None):
        self.model = str((cfg or {}).get("model") or "").strip() or gemini.FAST

    def complete(self, messages: list[dict], tools=None, timeout: float = 30.0, temperature=None):
        lines = [f"{m.get('role', 'user')}: {m.get('content', '')}" for m in messages or ()]
        prompt = "\n".join(lines)
        text = gemini.text(prompt, tier=self.model, timeout_ms=int(max(2.0, timeout) * 1000))
        return text, []


def build(cfg: dict | None = None) -> GeminiLLM:
    return GeminiLLM(cfg)
