"""core/own_voice.py — optional user-supplied ElevenLabs TTS helper."""
from __future__ import annotations

from core import secretstore
from memory.config_manager import load_api_keys, update_config


def get_config() -> dict:
    raw = load_api_keys().get("own_voice")
    if not isinstance(raw, dict):
        return {"enabled": False, "api_key": "", "voice_id": ""}
    key = secretstore.reveal(str(raw.get("api_key") or ""), "own_voice:api_key")
    return {
        "enabled": bool(raw.get("enabled", False)),
        "api_key": key,
        "voice_id": str(raw.get("voice_id") or "").strip(),
    }


def save_config(enabled: bool, api_key: str, voice_id: str) -> None:
    update_config(own_voice={
        "enabled": bool(enabled),
        "api_key": secretstore.protect(str(api_key or "").strip(), "own_voice:api_key"),
        "voice_id": str(voice_id or "").strip(),
    })
