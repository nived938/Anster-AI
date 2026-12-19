"""
Plugin — WhatsApp voice & video calling.

`send_message` can already open WhatsApp and find a person. What it cannot do
is the thing you actually want half the time: *ring* them. This plugin finishes
that journey — "call Yusuf on WhatsApp", "görüntülü ara Yusuf'u", "video call
mum" — and hangs up again when you ask.

NEEDS  _whatsapp_core.py  NEXT TO IT
    The driver — finding WhatsApp, opening a conversation, reading back who is
    on screen, pressing the control — lives in that shared file, because the
    incoming-call plugin needs exactly the same driver. Download both.

THREE SYSTEMS, ONE BEHAVIOUR
    The core offers three ways to reach WhatsApp and this plugin does not care
    which one it gets:

      Windows   the desktop app, through UI Automation
      macOS     the desktop app, through the Accessibility API (beta)
      Linux     WhatsApp Web in a Playwright-driven browser — there is no
                official WhatsApp desktop client for Linux at all

    ⚙ → WHATSAPP → Transport is 'auto' by default, which prefers the desktop
    app because that is what most people run and a call placed there rings in
    the real application on the real audio devices. Set it to 'web' and every
    system uses the browser instead.

IT PRESSES THE CONTROL, NOT A PIXEL
    On every transport the call button is *invoked* — Invoke on Windows, AXPress
    on macOS, a click on the element's own reported rectangle on the web. No
    cursor offsets, no DPI arithmetic, nothing that breaks when the window moves
    to a second monitor or is partly covered.

IT CHECKS WHO IT IS ABOUT TO RING
    This is the difference between a convenience and an embarrassment. After
    searching, it reads back *who is actually on screen* and compares it with
    who you asked for. A mismatch does not dial — it returns a question, and
    only calls once you have agreed.

    A wrong tap sends a real phone call to a real person. Refusing to guess is
    the whole point.

FOR EVERY LANGUAGE
    There is not one hardcoded UI string on the critical path. The call buttons
    are found by name across ~20 languages, and when the name is unfamiliar the
    plugin falls back to *layout*: the conversation title is by far the widest
    element in the header band, and the action buttons sit to the right of it in
    a fixed order. Contact names are typed through the clipboard, which is the
    only way ş, ü, я and 漢 survive.
"""
from __future__ import annotations

# ── Embedded helper module loader (auto-generated single-file bundle) ─────────
def _install_embedded_plugins(payloads: dict[str, str], plugin_file: str, plugin_mod_name: str) -> None:
    import base64
    import importlib.abc
    import importlib.util
    import sys
    import types
    import zlib
    from pathlib import Path

    plugins_dir = str(Path(plugin_file).resolve().parent)
    pkg = sys.modules.get("plugins")
    if pkg is None:
        pkg = types.ModuleType("plugins")
        pkg.__path__ = [plugins_dir]
        pkg.__package__ = "plugins"
        sys.modules["plugins"] = pkg
    elif hasattr(pkg, "__path__") and plugins_dir not in pkg.__path__:
        pkg.__path__.append(plugins_dir)

    if "." in plugin_mod_name:
        p_name, short = plugin_mod_name.rsplit(".", 1)
        parent = sys.modules.get(p_name)
        cur_mod = sys.modules.get(plugin_mod_name)
        if parent is not None and cur_mod is not None:
            setattr(parent, short, cur_mod)

    registry = getattr(sys, "_jarvis_embedded_plugins", None)
    if registry is None:
        registry = {}
        sys._jarvis_embedded_plugins = registry
    for mod_name, b64_blob in payloads.items():
        if mod_name not in registry:
            src = zlib.decompress(base64.b64decode(b64_blob.encode("ascii"))).decode("utf-8")
            registry[mod_name] = (src, plugin_file)

    class _EmbeddedLoader(importlib.abc.Loader):
        def __init__(self, fullname: str):
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            src, origin = registry[self.fullname]
            module.__file__ = origin
            module.__package__ = self.fullname.rpartition(".")[0]
            if "." in self.fullname:
                p_name, c_name = self.fullname.rsplit(".", 1)
                parent = sys.modules.get(p_name)
                if parent is not None:
                    setattr(parent, c_name, module)
            code = compile(src, f"<embedded:{self.fullname}@{origin}>", "exec")
            exec(code, module.__dict__)

    class _EmbeddedFinder(importlib.abc.MetaPathFinder):
        _is_jarvis_embedded_finder = True

        def find_spec(self, fullname, path=None, target=None):
            if fullname in registry:
                return importlib.util.spec_from_loader(fullname, _EmbeddedLoader(fullname))
            return None

    if not any(getattr(f, "_is_jarvis_embedded_finder", False) for f in sys.meta_path):
        sys.meta_path.append(_EmbeddedFinder())

_EMBEDDED_PAYLOADS = {
    'plugins._whatsapp_core': (
        "eNrkvVtvJFe2JvbOXxEnCzPM7E6mWFWSWk2J3UOxWCoeVZE1JEslTamcFcyMJKMrMyI7I7JYbLWMfvR5MGzAYxgzsHGMsWHA"
        "b2MYNvzQb22/n/kJp4ExPP/C61uXfYmMJCl127AhndNSMjNix459WXtdvvWtTqezcXqZLrJx8vIyrau9+TxJR6OsqpJpep0t"
        "kkm5SOrLLPnbvZOvDk/9RfPp8iIvqsHGxtHxWbKXPH/64ovDo0FyRtdOs3ScFxfJshhni2pULrLkbZbNK25oWqZjtLsoZ0m9"
        "yNIaV+Z1klZJWWQbXVz+gbQ+lGsH8+ukepvT/W+GP6M/3vT6SfY+HdXT62Sav82S4UVZXkyzIW7li7PFu4yftvHFLM2nH+yn"
        "06wYp4tknuaLJC3GyXC+yIs6W7Tck+hP1Lu8HCSnl/mc+reRTsviosrHWXKFMUjn8+EonU5xLxp0X14s08WYvv00ySdJmiyp"
        "4WRcXhV4l4q+kFfbuMrry3JZ482DUUmnNCLj66RIZ9qZWV5VGKFJPs1sMmY06i+ffJOcPaEZeXz49CA5+Prw9Ox0I6F/Vnp3"
        "sciu6LmjcjafZnXmp3C8yN/RM2kW8VZ5XWXTSZ9fJqPvr7m1aV5kSTlBN69ohl7mBb1Llbw4TPaWdTmj2SuLAU1/lY1KulFe"
        "jvqY0oQW1RVNP7VPj6ZX4PbQqSopsmwsr1fRi2pH5NFp8jQvlu9l3C7pkUUZ9Dir3tYlrVD6XJfcIN+b4HH0tslpya3qm83K"
        "d7SuL7NF1k/Os8sczRcJT+4kHdGXmAS6itYn9bjg9mgNJjlGapYVNb+e3ZrXNOxnTw6Sw6Ozg5PHe/sHfMNecragV52XC5rM"
        "KulUJb3RVXpNHUxoMkeXrvudQXJY0wgUNJnUHjpKL9JPynlWJKkMT1lQxyt+bh+3j5PzdPSWJrVE47Tml/Se19TLpBotsowu"
        "mi+wWdEYxjY5X9Z1WVR9bq7KeERpLVXpRSYDXGWZjILMCt814D5ikvf3jrCfxyX+WGR4K3psxa0ti2o5xzc0qIuUnrjgYUMP"
        "anoQNUYDhAvPLqlrWDVYqzvyXWJr55HOYbyGkvQipYUom6FtvlmyaEvNf8pFTqsunTYmrh8sAOr8iPp6QX/++Q//kpfdmsYO"
        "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"
    ),
    'plugins._whatsapp_guard': (
        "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"
        "e9NK6L4sOuh6VVG1grj2MeznVrfd+T/PSywl"
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import threading

from plugins import _whatsapp_core as wa
from memory.config_manager import get_assistant_name


# ─────────────────────────────────────────────────────────────────────────────
# Tool declaration (unified WhatsApp Calls + Incoming Call Guard)
# ─────────────────────────────────────────────────────────────────────────────
from plugins import _whatsapp_guard as wg

PLUGIN = {
    "level": "basic",
    "label": "WhatsApp calls & call guard",
    "summary": "Places WhatsApp calls and watches/answers/declines incoming calls by voice.",
    "setup": [
        "Needs WhatsApp Desktop installed and signed in.",
        "Say: \"Call Mom on WhatsApp\", \"Video call Ali\", or \"Guard my WhatsApp calls.\"",
        "In these settings: transport options plus who is always announced, declined, and auto-reply message.",
    ],
    "name": "whatsapp_call",
    "description": (
        "Places OUTGOING WhatsApp calls, ends a call in progress, AND watches/handles "
        "INCOMING WhatsApp calls (answer, decline, auto-reply, status, probe). "
        "1) OUTGOING CALLS: Use when the user wants to CALL, ring, phone or video call "
        "somebody, optionally leaving/saying a message (e.g. 'call Yusuf on WhatsApp', "
        "'call Malu and tell her I am busy', 'video call my brother', 'hang up'). "
        "Put the contact's name as saved into 'contact' (do NOT include 'my' — 'call my dude' -> contact='dude'), "
        "'call_type'='voice'|'video' (default 'voice'), and optional 'message'. "
        "CONFIRMATION RULE: if the tool reports opening a different conversation than asked, "
        "relay its question and only pass confirm=true once agreed. "
        "2) INCOMING CALL GUARD: Use to watch or respond to incoming calls: action='on' (with "
        "mode='announce'|'auto_reply'|'auto_decline'), 'off', 'status', 'accept', 'decline', "
        "'decline_message', 'accept_message', 'accept_speak' (you speak 'message' to the caller), "
        "or 'probe' (only when explicitly asked to debug call detection). "
        "If the tool reports a message was NOT sent, say so plainly."
    ),
    "brief": (
        "Places WhatsApp calls (contact, call_type, action='call'|'hangup') and handles incoming "
        "calls / call guard (action='on'|'off'|'status'|'accept'|'decline'|'decline_message'|'accept_message'|'accept_speak')."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "contact": {
                "type": "STRING",
                "description": (
                    "Who to call, spelled as saved in WhatsApp (or phone number). "
                    "Required for outgoing call; not needed for 'hangup' or incoming guard actions."
                ),
            },
            "call_type": {
                "type": "STRING",
                "description": "'voice' for audio call (default) or 'video' for video call.",
                "enum": ["voice", "video"],
            },
            "message": {
                "type": "STRING",
                "description": (
                    "Optional message to tell the person on an outgoing call, OR reply/spoken text "
                    "for incoming guard actions ('decline_message', 'accept_message', 'accept_speak', or 'on'+mode='auto_reply')."
                ),
            },
            "action": {
                "type": "STRING",
                "description": (
                    "Outgoing: 'call' (default when calling a contact), 'hangup'. "
                    "Incoming Guard: 'on' start watching, 'off' stop watching, 'status' report state/missed calls, "
                    "'accept' answer ringing call, 'decline' refuse it, 'decline_message' refuse and text caller, "
                    "'accept_message' answer and text caller, 'accept_speak' answer and speak 'message' then hang up, "
                    "'probe' 30s control debug."
                ),
                "enum": [
                    "call", "hangup",
                    "on", "off", "status",
                    "accept", "decline", "decline_message", "accept_message", "accept_speak",
                    "probe",
                ],
            },
            "mode": {
                "type": "STRING",
                "description": (
                    "Only for incoming call guard action='on': 'announce' (default), 'auto_reply' "
                    "(decline and text caller), or 'auto_decline' (decline silently without texting)."
                ),
                "enum": ["announce", "auto_reply", "auto_decline"],
            },
            "confirm": {
                "type": "BOOLEAN",
                "description": "Set true only after user confirms calling a mismatched contact name.",
            },
        },
        "required": [],
    },
}


def _unified_settings_fields() -> list[dict]:
    fields = [
        {"key": "transport", "label": "How to reach WhatsApp", "type": "choice",
         "options": ["Auto (recommended)", "Desktop app (Windows / macOS)",
                     "WhatsApp Web (your signed-in browser)"]},
        {"key": "app_name", "label": "Desktop app name (optional)", "type": "text",
         "placeholder": "WhatsApp"},
        {"key": "verify_contact", "label": "Ask before calling if chat title differs",
         "type": "toggle", "default": True},
        {"key": "launch_wait", "label": "Seconds to wait for WhatsApp to open",
         "type": "text", "placeholder": str(wa.DEFAULTS["launch_wait"])},
        {"key": "search_wait", "label": "Seconds to wait for contact search",
         "type": "text", "placeholder": str(wa.DEFAULTS["search_wait"])},
        {"key": "busy_message",
         "label": "Call guard: message for callers (texted on auto-reply)",
         "type": "text",
         "placeholder": "I can't take your call right now."},
        {"key": "always_announce",
         "label": "Call guard: always announce these (comma-separated names)",
         "type": "text", "placeholder": "Anne, Yusuf"},
        {"key": "always_decline",
         "label": "Call guard: always decline these (comma-separated names)",
         "type": "text", "placeholder": "Spam, Unknown"},
        {"key": "decline_unknown",
         "label": "Call guard: auto-decline callers whose name cannot be read",
         "type": "toggle", "default": False},
    ]
    return fields


# ─────────────────────────────────────────────────────────────────────────────
# ⚙ settings-tab CHECK button — read-only, rings nobody
# ─────────────────────────────────────────────────────────────────────────────
def _self_check(_values: dict):
    """Report on every transport this system could use, not just the chosen one.

    Somebody whose desktop path is broken needs to see that the web path works,
    and somebody who set 'web' by mistake needs to see that their desktop app
    was fine. One press, the whole picture, each failing line carrying the
    command or the action that resolves it.
    """
    conf = wa.cfg()
    lines: list[str] = []
    any_ok = False

    cls, why = wa.choose(conf)
    lines.append(f"Transport setting: {conf['transport']}"
                 + (f"  →  {cls.label}" if cls else "  →  nothing usable"))
    if not cls and why:
        lines.append(f"  ✗ {why}")
    lines.append("")

    for candidate in wa.transports_for_diagnosis(conf):
        lines.append(f"{candidate.label}")
        usable, unusable_why = candidate.usable()
        if not usable:
            lines.append(f"  ✗ {unusable_why}")
            lines.append("")
            continue
        try:
            ok, detail = candidate().diagnose(conf)
        except Exception as e:
            ok, detail = False, [f"  ✗ the check itself failed: {e}"]
        lines.extend(detail)
        any_ok = any_ok or ok
        lines.append("")

    lines.append("Ready." if any_ok else "Fix the ✗ lines above, then press CHECK again.")
    return any_ok, "\n".join(lines).strip()


# ─────────────────────────────────────────────────────────────────────────────
# HUD helpers (no-ops when player is None)
# ─────────────────────────────────────────────────────────────────────────────
def _panel(player, line: str) -> None:
    if not player:
        return
    try:
        player.show_content("📞 WHATSAPP", line)
    except Exception:
        pass


def _log(player, msg: str) -> None:
    if player:
        try:
            player.write_log(msg)
        except Exception:
            pass


def _say(player, instruction: str) -> None:
    if player and hasattr(player, "request_say"):
        try:
            player.request_say(instruction)
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────
_lock = threading.Lock()
_busy = {"running": False}


# Gated by a person, never by the model (core/confirm): the button on screen,
# or on the phone during a phone turn. A step the phone already confirmed runs
# straight through (core/phonegate.confirmed_run), so nothing is asked twice.
def _run_outgoing_call(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters or {}
    action = str(p.get("action") or "call").strip().lower()
    contact = str(p.get("contact") or "").strip()
    if action in ("hangup", "hang_up", "end", "end_call") or not contact:
        return _run_unconfirmed(parameters, player, session_memory)
    from core import confirm
    from core.i18n import t
    return confirm.request(
        key="whatsapp_call", title=t("confirm.call", to=contact), detail="",
        run=lambda: _run_unconfirmed(parameters, player, session_memory), on_behalf=True)


def _run_unconfirmed(parameters: dict, player=None, session_memory=None) -> str:
    params = parameters or {}
    action = (params.get("action") or "call").strip().lower()
    contact = (params.get("contact") or "").strip()
    call_type = (params.get("call_type") or "voice").strip().lower()
    if call_type not in ("voice", "video"):
        call_type = "voice"
    confirmed = bool(params.get("confirm"))

    conf = wa.cfg()
    transport_cls, why = wa.choose(conf)
    if transport_cls is None:
        return f"I can't reach WhatsApp on this system: {why}."

    if action in ("hangup", "hang_up", "end", "end_call"):
        return _hangup(player, conf)

    if not contact:
        return "Who should I call on WhatsApp?"

    spoken = "video call" if call_type == "video" else "voice call"

    message = str(params.get("message") or "").strip()

    # Hand the work to a thread and answer straight away.
    with _lock:
        if _busy["running"]:
            return "I'm already placing a call — one moment."
        _busy["running"] = True

    threading.Thread(
        target=_place_call,
        args=(player, contact, call_type, spoken, confirmed, conf, message),
        daemon=True, name="whatsapp-call",
    ).start()
    return f"status=dialling contact={contact} type={call_type}" + (f" message=\"{message}\"" if message else "")


def _hangup(player, conf: dict) -> str:
    transport, why = wa.get(conf)
    if transport is None:
        return f"I couldn't reach WhatsApp: {why}."
    try:
        if transport.hangup():
            _log(player, f"{get_assistant_name()}: WhatsApp call ended.")
            return "Call ended."
    except wa.Unsupported as e:
        return f"I can't end the call here — {e}."
    return ("I couldn't find the hang-up button — the call window may not be "
            "open, or it doesn't publish that control. End it from the call "
            "window and I'll stay out of the way.")


def _place_call(player, contact: str, call_type: str, spoken: str,
                confirmed: bool, conf: dict, message: str = "") -> None:
    """The part that takes seconds. Speaks only when something needs saying:
    silence here means it went through, and the panel already shows it."""
    try:
        outcome = _do_call(player, contact, call_type, spoken, confirmed, conf)
    except Exception as e:
        print(f"[WhatsAppCall] {type(e).__name__}: {e}")
        outcome = f"the call to {contact} failed: {e}"
    finally:
        with _lock:
            _busy["running"] = False

    if outcome:
        _say(player, "Tell the user, in one short sentence in their own "
                     f"language: {outcome}")
        _log(player, f"{get_assistant_name()}: {outcome}")
    elif message:
        _say(player, "Tell the user, in one short sentence in their own "
                     f"language: Calling {contact} on WhatsApp to say: {message}")
        _log(player, f"{get_assistant_name()}: Calling {contact} on WhatsApp to convey message: {message}")


def _do_call(player, contact: str, call_type: str, spoken: str,
             confirmed: bool, conf: dict) -> str:
    """Returns '' when the call was placed, or what to tell the user instead."""
    try:
        _log(player, f"{get_assistant_name()}: Opening WhatsApp…")
        transport, why = wa.get(conf)
        if transport is None:
            return f"{why}, so nobody was called"

        transport.focus()

        # Already on the right conversation? Then don't disturb it — this is the
        # fast path, and it skips the search entirely.
        chat = transport.current_chat()
        opened = chat.raw_title if chat else ""
        if not (chat and wa.names_match(contact, opened)):
            chat = transport.open_chat(contact, conf, before=opened)

        if not chat:
            return (f"the conversation header could not be read, so {contact} "
                    f"was NOT called and nothing was dialled")

        shown = chat.name(contact)
        if conf["verify_contact"] and not wa.names_match(contact, chat.raw_title) \
                and not confirmed:
            return (f"you searched for '{contact}' but the conversation that "
                    f"opened is '{shown}', so you have NOT dialled - ask whether "
                    f"to {spoken} '{shown}' instead")

        ok, how = transport.press_call(chat, call_type)
        if not ok:
            if how == "no-button":
                return (f"'{shown}' is open but offers no {spoken}, so nothing "
                        f"was dialled")
            return (f"the {spoken} button for '{shown}' could not be pressed, so "
                    f"nothing was dialled")

    except wa.Unsupported as e:
        return f"{e}, so nothing was dialled"
    except Exception as e:
        print(f"[WhatsAppCall] {type(e).__name__}: {e}")
        return f"the WhatsApp call failed: {e}"

    # Success says nothing. The user was told the call was being placed before
    # it was, the phone is now ringing in their ear, and a second announcement
    # over the top of it is noise. The panel and the log carry the record.
    _panel(player, f"{'📹' if call_type == 'video' else '📞'}  {spoken.title()}\n{shown}")
    _log(player, f"{get_assistant_name()}: Calling {shown} on WhatsApp — {spoken}.")
    return ""


_GUARD_ACTIONS = {
    "on", "off", "stop", "disable", "status",
    "accept", "answer", "accept_message", "answer_message",
    "accept_speak", "answer_speak",
    "decline", "reject", "decline_message",
    "probe", "debug", "test",
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    p = dict(parameters or {})
    action = str(p.get("action") or "").strip().lower()
    contact = str(p.get("contact") or "").strip()
    mode = str(p.get("mode") or "").strip().lower()

    if action == "hangup":
        return _run_outgoing_call(p, player=player, session_memory=session_memory)

    if action in _GUARD_ACTIONS:
        with wg._lock:
            has_pending = wg._state.get("pending") is not None
        if contact and not has_pending and action not in (
            "accept", "answer", "decline", "reject", "status", "off", "stop", "disable"
        ):
            return _run_outgoing_call(p, player=player, session_memory=session_memory)
        return wg.run(p, player=player, session_memory=session_memory)

    if mode and not contact:
        p.setdefault("action", "on")
        return wg.run(p, player=player, session_memory=session_memory)

    return _run_outgoing_call(p, player=player, session_memory=session_memory)


PLUGIN_SETTINGS = {
    "namespace": wa.NS,
    "title": "📞  WHATSAPP & CALL GUARD",
    "fields": _unified_settings_fields(),
    "action": {"label": "CHECK WHATSAPP", "run": lambda values: _self_check(values)},
    "actions": (
        [
            {"label": "CHECK WHATSAPP", "run": lambda values: _self_check(values)},
            {"label": "USE THE ASSISTANT'S MIC FOR CALLS", "run": wg._use_jarvis_mic_for_calls},
        ]
        if wa.IS_WINDOWS
        else [{"label": "CHECK WHATSAPP", "run": lambda values: _self_check(values)}]
    ),
}
