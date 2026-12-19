"""providers/tts_openai.py — OpenAI-compatible TTS endpoint provider."""
from __future__ import annotations

import httpx

from providers import _speakable, _voice_cache
from providers.base import Field

PROVIDER = {
    "id": "openai_tts",
    "kind": "tts",
    "label": "OpenAI-compatible TTS",
    "hint": "Any /v1/audio/speech endpoint (OpenAI, Kokoro, Speaches, etc.).",
    "requires": ("httpx",),
    "install": "httpx",
    "needs": (
        Field("base_url", "Base URL", default="https://api.openai.com/v1"),
        Field("api_key", "API Key", kind="secret", required=False),
        Field("model", "Model", default="gpt-4o-mini-tts"),
        Field("voice", "Voice", default="alloy"),
    ),
    "caps": {"audio_out": True},
    "factory": lambda cfg=None: OpenAITTS(cfg),
}


def available() -> bool:
    return True


class OpenAITTS:
    def __init__(self, cfg: dict | None = None):
        c = cfg or {}
        self.base_url = str(c.get("base_url") or "https://api.openai.com/v1").rstrip("/")
        self.api_key = str(c.get("api_key") or "").strip()
        self.model = str(c.get("model") or "gpt-4o-mini-tts").strip()
        self.voice = str(c.get("voice") or "alloy").strip()

    def synthesize(self, text: str, voice: str | None = None, sample_rate: int = 24000) -> bytes:
        spoken = _speakable.speakable(text)
        v = (voice or self.voice).strip()
        cached = _voice_cache.get(spoken, f"oai:{self.model}:{v}", sample_rate)
        if cached:
            return cached
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "voice": v,
            "input": spoken,
            "response_format": "pcm",
        }
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(f"{self.base_url}/audio/speech", json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.content
        if data:
            _voice_cache.put(spoken, f"oai:{self.model}:{v}", data, sample_rate)
        return data


def build(cfg: dict | None = None) -> OpenAITTS:
    return OpenAITTS(cfg)
