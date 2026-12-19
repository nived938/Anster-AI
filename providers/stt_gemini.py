"""providers/stt_gemini.py — Gemini multimodal audio transcription provider."""
from __future__ import annotations

import io
import wave

from core import gemini
from providers.base import Field

PROVIDER = {
    "id": "gemini_stt",
    "kind": "stt",
    "label": "Gemini Audio STT",
    "hint": "Transcribe speech via Gemini's audio understanding API.",
    "needs": (
        Field("model", "Model", default="gemini-2.5-flash"),
    ),
    "factory": lambda cfg=None: GeminiSTT(cfg),
}


def available() -> bool:
    return bool(gemini.api_key())


class GeminiSTT:
    def __init__(self, cfg: dict | None = None):
        self.model = str((cfg or {}).get("model") or "").strip() or gemini.FAST

    def transcribe(self, pcm: bytes, sample_rate: int = 16000, language: str = "") -> str:
        if not pcm:
            return ""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(int(sample_rate))
            wf.writeframes(pcm)
        from google.genai import types as gtypes
        hint = f" Language hint: {language}." if language else ""
        parts = [
            gtypes.Part.from_bytes(data=buf.getvalue(), mime_type="audio/wav"),
            f"Transcribe this audio accurately. Output ONLY the spoken words.{hint}",
        ]
        return gemini.text(parts, tier=self.model, timeout_ms=25000)


def build(cfg: dict | None = None) -> GeminiSTT:
    return GeminiSTT(cfg)
