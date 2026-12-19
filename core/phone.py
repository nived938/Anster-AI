"""core/phone.py — unified facade over JARVIS Phone App (E2EE) and Telegram bot."""
from __future__ import annotations

from core import phoneapp
from memory.config_manager import get_phone_link, get_remote_mode, save_phone_link


def link() -> dict:
    return get_phone_link()


def linked() -> bool:
    lk = link()
    return bool(lk.get("bot_token") and lk.get("owner_id"))


def is_app() -> bool:
    lk = link()
    return lk.get("kind") == "app" or str(lk.get("api_base") or "").startswith("http://127.0.0.1")


def api_base() -> str:
    lk = link()
    return str(lk.get("api_base") or "https://api.telegram.org").rstrip("/")


def api_address(raw: str | None) -> str:
    """Return a normalized API base URL (loopback http or public https), or ''."""
    s = str(raw or "").strip().rstrip("/")
    if s.startswith("http://127.0.0.1:") or s.startswith("http://localhost:") or s.startswith("https://"):
        return s
    return ""


def telegram_settings(cfg: dict | None = None) -> dict:
    """Return telegram_remote config overlaid with linked phone bot/app credentials."""
    out = dict(cfg or {})
    lk = link()
    if lk.get("bot_token"):
        out["bot_token"] = lk["bot_token"]
        if lk.get("owner_id"):
            out["allowed_chat_ids"] = str(lk["owner_id"])
    return out


def summary() -> dict:
    lk = link()
    rm = get_remote_mode()
    return {
        "linked": linked(),
        "kind": "app" if is_app() else ("telegram" if linked() else "none"),
        "owner_name": str(lk.get("owner_name") or ""),
        "bot_username": str(lk.get("bot_username") or ""),
        "master": bool(rm.get("master", False)),
        "accept_commands": bool(rm.get("accept_commands", False)),
        "allow_screen": bool(rm.get("allow_screen", False)),
        "files_in": bool(rm.get("files_in", False)),
        "files_out": bool(rm.get("files_out", False)),
        "speak_phone_answers": bool(rm.get("speak_phone_answers", False)),
    }


def disconnect(wipe_local: bool = True) -> dict:
    if is_app() or phoneapp.running():
        return phoneapp.disconnect(wipe_db=wipe_local)
    save_phone_link({})
    return {"ok": True}
