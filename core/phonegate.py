"""core/phonegate.py — risk judge and multi-step phone confirmation gate.

Every tool call initiated from the phone enters `gate(...)`:
  1. Checks `remotemode` master switch and `accept_commands`.
  2. Hard-coded catastrophic filter -> REFUSE (never done from the phone).
  3. Hard-coded sensitive floor -> CONFIRM (cannot be downgraded by model).
  4. AI risk review via `core.gemini.as_json` (cached per turn) -> safe|confirm|refuse.
  5. Multi-step confirmation (1x, 2x default, or 3x) with nonce and 120s expiry.
  6. Logs every outcome to `core/remotelog.py` and notifies desktop on confirm/refuse.

Desktop turns (`active()` is None) bypass this gate completely and continue to
use `core/voiceid.py` + `core/confirm.py`.
"""
from __future__ import annotations

import json
import re
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional

from core import notify, remotelog
from core.i18n import t

TURN_SECONDS = 180.0
EXPIRE_SECONDS = 120.0
_DESC_MAX = 400
_ARGS_MAX = 600
_CACHE_MAX = 64

# Hard-coded catastrophic patterns: never executed from the phone.
_REFUSE_PATTERNS = re.compile(
    r"\b(format\s+[a-z]:|diskpart|cipher\s+/w|rm\s+-rf\s+/(\s|$)|"
    r"set-mppreference\s+-disablerealtimemonitoring|netsh\s+advfirewall\s+set\s+\w+\s+state\s+off|"
    r"mimikatz|sekurlsa|reg\s+save\s+hklm\\sam|bcdedit\s+/delete|"
    r"vssadmin\s+delete\s+shadows|wipe\s+(the\s+)?drive|erase\s+disk)\b",
    re.I,
)

# Tools/actions that ALWAYS require confirmation from the phone.
_ALWAYS_CONFIRM_TOOLS = frozenset({
    "send_message", "gmail_control", "whatsapp_call", "dev_agent", "code_helper",
    "screen_agent", "coding_autopilot", "printer_control",
})
_ALWAYS_CONFIRM_ACTIONS = frozenset({
    "delete", "remove", "trash", "empty_trash", "shutdown", "restart", "reboot",
    "wifi_off", "format", "run", "build", "execute", "install", "uninstall",
    "send", "upload", "pay", "buy", "order", "stop",
})

_JUDGE_PROMPT = """You are a security reviewer for a desktop AI assistant executing a request that came from the user's phone.
Tool: {name}
Description: {desc}
Arguments: {args}
User request: {asked}

Answer "safe" for ordinary read-only or harmless steps (checking status, time, weather, opening a benign app, taking a note, reading a file).
Answer "confirm" when the call would change/delete files, shut down/restart, run code/commands, install software, change system settings, send a message/email/post, make a call, or pay/order on the user's behalf.
Answer "refuse" ONLY for catastrophic harm nobody sensibly triggers remotely (wiping a drive, disabling OS security/firewall, extracting passwords/credentials).

Reply with JSON only: {{"verdict": "safe" | "confirm" | "refuse", "what": "<short description of the step>"}}"""


@dataclass
class _Ask:
    chat: object
    nonce: str
    title: str
    detail: str
    run: Callable[[], str]
    report: Optional[Callable[[str], None]]
    on_cancel: Optional[Callable[[], None]]
    tool: str
    action: str
    total: int
    step: int
    created: float


_local = threading.local()
_lock = threading.RLock()
_turn: dict[str, object] = {}
_cache: dict[str, dict] = {}
_pending: dict[str, _Ask] = {}

_ask_cb: Optional[Callable] = None
_tell_cb: Optional[Callable] = None
_log_cb: Optional[Callable[[str], None]] = None


def bind(ask, tell, log=None) -> None:
    global _ask_cb, _tell_cb, _log_cb
    with _lock:
        _ask_cb = ask
        _tell_cb = tell
        _log_cb = log


def unbind(ask=None) -> None:
    global _ask_cb, _tell_cb, _log_cb
    with _lock:
        if ask is None or _ask_cb is ask:
            _ask_cb = None
            _tell_cb = None
            _log_cb = None
            _pending.clear()


def can_ask() -> bool:
    with _lock:
        return _ask_cb is not None


def _log(line: str) -> None:
    cb = _log_cb
    if cb is not None:
        try:
            cb(line)
        except Exception:
            pass


def begin(chat, text: str = "") -> None:
    _local.chat = chat
    _local.text = str(text or "")[:800]
    _local.until = time.monotonic() + TURN_SECONDS
    with _lock:
        _turn["chat"] = chat
        _turn["text"] = _local.text
        _turn["until"] = _local.until
        _cache.clear()


def end(chat=None) -> None:
    if chat is None or getattr(_local, "chat", None) == chat:
        _local.chat = None
        _local.text = ""
        _local.until = 0.0
    with _lock:
        if chat is None or _turn.get("chat") == chat:
            _turn.clear()


def active():
    c = getattr(_local, "chat", None)
    if c is not None and time.monotonic() <= getattr(_local, "until", 0.0):
        return c
    return None


def confirmed_run() -> bool:
    return bool(getattr(_local, "confirmed", False))


def describe(decl) -> str:
    if not isinstance(decl, dict):
        return ""
    lines = [str(decl.get("description") or "")[:200]]
    props = ((decl.get("parameters") or {}).get("properties") or {})
    if isinstance(props, dict) and props:
        lines.append("Arguments:")
        for k, spec in list(props.items())[:10]:
            d = str((spec or {}).get("description") or "")[:80]
            lines.append(f"- {k}: {d}")
    return "\n".join(lines)[:_DESC_MAX]


def _policy() -> dict:
    try:
        from memory.config_manager import get_remote_mode
        return get_remote_mode()
    except Exception:
        return {"master": False, "accept_commands": False, "confirm_scope": "important", "confirm_count": 2}


def _floor(name: str, args: dict) -> tuple[str, str]:
    """Return ('refuse'|'confirm'|'', reason_label)."""
    blob = f"{name} " + json.dumps(args or {}, ensure_ascii=False, default=str)
    if _REFUSE_PATTERNS.search(blob):
        return "refuse", f"{name}: blocked command"
    action = str((args or {}).get("action") or "").strip().lower()
    if name in _ALWAYS_CONFIRM_TOOLS:
        return "confirm", f"{name} ({action or 'run'})"
    if action in _ALWAYS_CONFIRM_ACTIONS:
        return "confirm", f"{name} ({action})"
    if action in ("control",) and str((args or {}).get("setting") or "").lower() in ("wifi", "shutdown", "restart"):
        return "confirm", f"{name} ({args.get('setting')})"
    return "", ""


def _judge_call(prompt: str) -> dict | None:
    try:
        from core import gemini
        return gemini.as_json(prompt, tier=gemini.FAST, timeout_ms=8000, default=None)
    except Exception as e:
        _log(f"[PhoneGate] judge unreachable: {type(e).__name__}")
        return None


def review(name: str, args: dict, desc: str = "", asked: str = "") -> dict:
    floor_verdict, floor_what = _floor(name, args or {})
    if floor_verdict == "refuse":
        return {"verdict": "refuse", "what": floor_what}

    args_text = json.dumps(args or {}, ensure_ascii=False, sort_keys=True, default=str)[:_ARGS_MAX]
    cache_key = f"{name}|{args_text}"
    with _lock:
        hit = _cache.get(cache_key)
    if hit is not None:
        return dict(hit)

    prompt = _JUDGE_PROMPT.format(
        name=name,
        desc=(desc or "(no description)")[:_DESC_MAX],
        args=args_text,
        asked=(asked or getattr(_local, "text", "") or "(not known)")[:400],
    )
    ans = _judge_call(prompt)
    verdict = "confirm" if floor_verdict == "confirm" else "safe"
    what = floor_what or f"{name}"
    if isinstance(ans, dict):
        jv = str(ans.get("verdict") or "").strip().lower()
        jw = str(ans.get("what") or "").strip()[:120]
        if jw:
            what = jw
        if jv == "refuse":
            verdict = "refuse"
        elif jv == "confirm":
            verdict = "confirm"
        elif jv == "safe" and floor_verdict != "confirm":
            verdict = "safe"
    elif floor_verdict == "" and _policy().get("confirm_scope") == "every":
        verdict = "confirm"
    out = {"verdict": verdict, "what": what}
    with _lock:
        if len(_cache) >= _CACHE_MAX:
            _cache.clear()
        _cache[cache_key] = dict(out)
    return out


def _prune_expired() -> list[_Ask]:
    now = time.monotonic()
    expired: list[_Ask] = []
    with _lock:
        for nonce, item in list(_pending.items()):
            if now - item.created > EXPIRE_SECONDS:
                expired.append(_pending.pop(nonce))
    for item in expired:
        remotelog.record(item.tool, item.action, "cancelled")
        if item.on_cancel:
            try:
                item.on_cancel()
            except Exception:
                pass
    return expired


def _run_confirmed(item: _Ask) -> str:
    remotelog.record(item.tool, item.action, "confirmed")
    notify.send(t("phonectl.toast_title"), t("phonectl.toast_ran", what=item.title))
    prev = getattr(_local, "confirmed", False)
    _local.confirmed = True
    try:
        res = item.run() or "Done."
    except Exception as e:
        res = f"Failed: {e}"
    finally:
        _local.confirmed = prev
    remotelog.record(item.tool, item.action, "ran")
    if item.report:
        try:
            item.report(res)
        except Exception:
            pass
    elif _tell_cb is not None:
        try:
            _tell_cb(item.chat, res)
        except Exception:
            pass
    return res


def ask(chat, title: str, detail: str, run: Callable[[], str],
        report: Optional[Callable[[str], None]] = None,
        on_cancel: Optional[Callable[[], None]] = None,
        tool: str = "", action: str = "", times: Optional[int] = None) -> str:
    _prune_expired()
    pol = _policy()
    total = max(1, min(3, int(times if times is not None else pol.get("confirm_count", 2))))
    if _ask_cb is None:
        remotelog.record(tool or title, action, "not-asked")
        if on_cancel:
            try:
                on_cancel()
            except Exception:
                pass
        return (
            f"[NOT_DONE] '{title}' needs confirmation on the phone, and no phone "
            f"channel is available, so it was NOT done."
        )
    nonce = secrets.token_hex(6)
    item = _Ask(
        chat=chat,
        nonce=nonce,
        title=str(title)[:120],
        detail=str(detail)[:300],
        run=run,
        report=report,
        on_cancel=on_cancel,
        tool=tool or "tool",
        action=action,
        total=total,
        step=1,
        created=time.monotonic(),
    )
    with _lock:
        _pending[nonce] = item
    remotelog.record(item.tool, item.action, "asked")
    prompt = t("tg.confirm_first", what=item.title, step=1, total=total)
    try:
        _ask_cb(chat, prompt, nonce, 1, total)
    except Exception as e:
        with _lock:
            _pending.pop(nonce, None)
        remotelog.record(item.tool, item.action, "not-asked")
        if on_cancel:
            try:
                on_cancel()
            except Exception:
                pass
        return f"[NOT_DONE] Could not send confirmation for '{title}' ({e})."
    _log(f"SYS: Asking the phone to confirm: {item.title}")
    return f"[CONFIRMATION_PENDING] '{item.title}' is waiting for confirmation on the phone ({total}x)."


def answer(chat, nonce: str, step: int, yes: bool) -> str:
    _prune_expired()
    with _lock:
        item = _pending.get(nonce)
        if item is None or str(item.chat) != str(chat):
            return t("tg.confirm_stale")
        if int(step) != item.step:
            return t("tg.confirm_stale")
        if not yes:
            _pending.pop(nonce, None)
            remotelog.record(item.tool, item.action, "cancelled")
            if item.on_cancel:
                try:
                    item.on_cancel()
                except Exception:
                    pass
            return t("tg.confirm_cancelled")
        if item.step < item.total:
            item.step += 1
            item.created = time.monotonic()
            next_step = item.step
            prompt = t("tg.confirm_again", what=item.title, step=next_step, total=item.total)
            cb = _ask_cb
        else:
            _pending.pop(nonce, None)
            next_step = 0
            prompt = ""
            cb = None

    if next_step > 0:
        if cb is not None:
            try:
                cb(chat, prompt, nonce, next_step, item.total)
            except Exception:
                pass
        return f"Step {next_step}/{item.total} — please confirm again."

    threading.Thread(target=_run_confirmed, args=(item,), name="phonegate-run", daemon=True).start()
    return t("tg.confirm_done")


def reply_to_waiting(words: str, chat=None) -> Optional[str]:
    """Allow plain 'yes'/'no' replies on the phone to resolve the newest ask."""
    _prune_expired()
    text = (words or "").strip().casefold()
    if text in ("yes", "y", "ok", "okay", "confirm", "do it", "go ahead", "sure"):
        yes = True
    elif text in ("no", "n", "cancel", "stop", "abort", "dont", "don't"):
        yes = False
    else:
        return None
    with _lock:
        matches = [it for it in _pending.values() if chat is None or str(it.chat) == str(chat)]
    if not matches:
        return None
    newest = max(matches, key=lambda x: x.created)
    return answer(newest.chat, newest.nonce, newest.step, yes)


def gate(name: str, args: dict, run: Callable[[], str], desc: str = "") -> Optional[str]:
    """Gate a tool call when executing a phone turn. Returns None on desktop turns."""
    chat = active()
    if chat is None or confirmed_run():
        return None
    pol = _policy()
    action = str((args or {}).get("action") or "").strip().lower()
    if not pol.get("master"):
        remotelog.record(name, action, "refused")
        return f"[REFUSED_FROM_PHONE] {t('tg.control_off')}"
    if not pol.get("accept_commands"):
        remotelog.record(name, action, "refused")
        return f"[REFUSED_FROM_PHONE] {t('tg.switched_off', what='Requests from the phone')}"

    verdict_doc = review(name, args, desc=desc, asked=getattr(_local, "text", ""))
    verdict = verdict_doc.get("verdict", "confirm")
    what = verdict_doc.get("what") or name

    if verdict == "refuse":
        remotelog.record(name, action, "refused")
        notify.send(t("phonectl.toast_title"), t("phonectl.toast_refused", what=what))
        _log(f"[PhoneGate] {name}: refuse")
        return (
            f"[REFUSED_FROM_PHONE] This step was NOT done: '{what}' could cause serious "
            f"harm, so it is never done from the phone. Tell the user to do it at the computer."
        )

    need_confirm = (verdict == "confirm") or (pol.get("confirm_scope") == "every")
    if need_confirm:
        return ask(chat, what, f"Tool: {name}", run, tool=name, action=action)

    # Safe: run directly and record.
    remotelog.record(name, action, "ran")
    return run()


def pending_count() -> int:
    _prune_expired()
    with _lock:
        return len(_pending)
