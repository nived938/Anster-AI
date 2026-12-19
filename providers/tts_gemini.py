"""providers/tts_gemini.py — Gemini TTS provider with local PCM cache."""
from __future__ import annotations

from core import gemini
from providers import _speakable, _voice_cache
from providers.base import Field

PROVIDER = {
    "id": "gemini_tts",
    "kind": "tts",
    "label": "Gemini TTS",
    "hint": "Synthesize speech using Gemini audio output.",
    "needs": (
        Field("voice", "Voice", default="Charon"),
    ),
    "caps": {"audio_out": True},
    "factory": lambda cfg=None: GeminiTTS(cfg),
}


def available() -> bool:
    return bool(gemini.api_key())


class GeminiTTS:
    def __init__(self, cfg: dict | None = None):
        self.voice = str((cfg or {}).get("voice") or "Charon").strip() or "Charon"

    def synthesize(self, text: str, voice: str | None = None, sample_rate: int = 24000) -> bytes:
        spoken = _speakable.speakable(text)
        v = (voice or self.voice).strip()
        cached = _voice_cache.get(spoken, f"gemini:{v}", sample_rate)
        if cached:
            return cached
        from google.genai import types as gtypes
        cl = gemini.client(timeout_ms=25000)
        cfg = gtypes.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=gtypes.SpeechConfig(
                voice_config=gtypes.VoiceConfig(
                    prebuilt_voice_config=gtypes.PrebuiltVoiceConfig(voice_name=v)
                )
            ),
        )
        resp = cl.models.generate_content(model="gemini-2.5-flash-preview-tts", contents=spoken, config=cfg)
        for cand in getattr(resp, "candidates", None) or ():
            content = getattr(cand, "content", None)
            for part in getattr(content, "parts", None) or ():
                inline = getattr(part, "inline_data", None)
                data = getattr(inline, "data", None) if inline else None
                if data:
                    _voice_cache.put(spoken, f"gemini:{v}", data, sample_rate)
                    return bytes(data)
        return b""


def build(cfg: dict | None = None) -> GeminiTTS:
    return GeminiTTS(cfg)
