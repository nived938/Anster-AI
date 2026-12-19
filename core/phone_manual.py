"""core/phone_manual.py — manual @BotFather Telegram bot pairing (zero cloud server)."""
from __future__ import annotations

import re
import secrets
import time

import requests

_API = "https://api.telegram.org/bot{token}/{method}"
_TOKEN_RE = re.compile(r"(\d{6,12}:[A-Za-z0-9_\-]{30,50})")


def clean_token(raw: str) -> str:
    s = str(raw or "").strip().replace(" ", "")
    m = _TOKEN_RE.search(s)
    return m.group(1) if m else ""


def _call(token: str, method: str, params: dict | None = None, timeout: float = 15.0) -> tuple[int, dict]:
    url = _API.format(token=token, method=method)
    try:
        r = requests.post(url, json=params or {}, timeout=timeout)
        return r.status_code, r.json() if r.content else {}
    except requests.RequestException as e:
        return 0, {"description": str(e)}
    except ValueError:
        return 500, {"description": "invalid JSON"}


def check(raw_token: str) -> dict:
    """Validate a BotFather token and clear any conflicting webhook."""
    token = clean_token(raw_token)
    if not token:
        return {"ok": False, "result": "not-a-token"}
    status, doc = _call(token, "getMe")
    if status == 0:
        return {"ok": False, "result": "unreachable", "detail": doc.get("description", "")}
    if status in (401, 404) or not doc.get("ok"):
        return {"ok": False, "result": "refused", "detail": doc.get("description", f"HTTP {status}")}
    me = doc.get("result") or {}
    if not me.get("is_bot"):
        return {"ok": False, "result": "refused"}
    _call(token, "deleteWebhook", {"drop_pending_updates": False})
    return {
        "ok": True,
        "result": "ok",
        "token": token,
        "bot_id": me.get("id"),
        "bot_username": me.get("username") or "",
        "bot_name": me.get("first_name") or "",
    }


def new_code() -> str:
    return f"{secrets.randbelow(1000000):06d}"


def start_link(bot_username: str, code: str) -> str:
    uname = (bot_username or "").lstrip("@").strip()
    return f"https://t.me/{uname}?start={code}" if uname else ""


def _digits(text: str) -> str:
    return "".join(ch for ch in str(text or "") if ch.isdecimal())


def wait_owner(token: str, code: str, offset: int = 0, timeout: int = 10) -> dict:
    """Poll Telegram once looking for a /start <code> or bare <code> message."""
    status, doc = _call(
        token,
        "getUpdates",
        {"offset": offset, "timeout": timeout, "allowed_updates": ["message"]},
        timeout=timeout + 8,
    )
    if status == 409:
        return {"state": "busy", "offset": offset}
    if status == 0:
        return {"state": "unreachable", "offset": offset}
    if status != 200 or not doc.get("ok"):
        return {"state": "error", "detail": doc.get("description", f"HTTP {status}"), "offset": offset}
    target = _digits(code)
    next_off = offset
    for upd in doc.get("result") or ():
        uid = int(upd.get("update_id") or 0)
        next_off = max(next_off, uid + 1)
        msg = upd.get("message") or {}
        text = str(msg.get("text") or "").strip()
        if target and (target in _digits(text)):
            frm = msg.get("from") or {}
            chat = msg.get("chat") or {}
            return {
                "state": "paired",
                "offset": next_off,
                "owner_id": int(chat.get("id") or frm.get("id") or 0),
                "owner_name": str(frm.get("first_name") or frm.get("username") or "Owner"),
            }
    return {"state": "waiting", "offset": next_off}


def save_link(token: str, bot_id, bot_username: str, owner_id: int, owner_name: str) -> dict:
    from memory.config_manager import save_phone_link
    link = {
        "kind": "telegram",
        "bot_token": token,
        "bot_id": bot_id,
        "bot_username": bot_username,
        "owner_id": int(owner_id),
        "owner_name": str(owner_name or "Owner"),
        "api_base": "https://api.telegram.org",
        "linked_at": round(time.time(), 1),
    }
    save_phone_link(link)
    return link
