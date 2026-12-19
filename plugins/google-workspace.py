"""
plugins/google-workspace.py — Unified Gmail & Google Calendar voice plugin for JARVIS.

Merges _google_core.py, gmail_control.py, and calendar_control.py into a single
standalone plugin with shared OAuth Client ID / Client Secret settings and separate
per-service browser authorization buttons for Gmail and Google Calendar.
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
    'plugins._calendar_control': (
        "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"
        "CdKPoL8="
    ),
    'plugins._gmail_control': (
        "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"
    ),
    'plugins._google_core': (
        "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"
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────

from memory.config_manager import get_plugin_config, save_plugin_config
from plugins import _google_core as gc
from plugins import _gmail_control as _gmail
from plugins import _calendar_control as _cal

_WS_NS = "google_workspace"
_GMAIL_NS = _gmail._NS
_CALENDAR_NS = _cal._NS
_GMAIL_SCOPES = list(_gmail._SCOPES)
_CALENDAR_SCOPES = list(_cal._SCOPES)


def _resolve_shared_client(values: dict | None = None) -> tuple[str, str]:
    """Read OAuth Client ID & Secret from `values`, `google_workspace`, or legacy gmail/calendar configs."""
    vals = values or {}
    ws = get_plugin_config(_WS_NS) or {}
    gm = get_plugin_config(_GMAIL_NS) or {}
    ca = get_plugin_config(_CALENDAR_NS) or {}

    for src in (vals, ws, gm, ca):
        cid, sec, err = gc.read_client(src)
        if cid and sec and not err:
            return cid, sec

    raw_cid = gc._clean(vals.get("client_id") or ws.get("client_id") or gm.get("client_id") or ca.get("client_id"))
    raw_sec = gc._clean(vals.get("client_secret") or ws.get("client_secret") or gm.get("client_secret") or ca.get("client_secret"))
    return raw_cid, raw_sec


def _sync_client_to(target_ns: str, values: dict | None = None) -> dict:
    """Sync shared OAuth Client ID & Secret into `google_workspace` and `target_ns`."""
    cid, sec = _resolve_shared_client(values)
    if cid or sec:
        for ns in (_WS_NS, target_ns):
            existing = get_plugin_config(ns) or {}
            if gc._clean(existing.get("client_id")) != cid or gc._clean(existing.get("client_secret")) != sec:
                save_plugin_config(ns, {"client_id": cid, "client_secret": sec})
    return {"client_id": cid, "client_secret": sec}


# Seed shared namespace from existing gmail/calendar credentials on first load if empty
try:
    _ws_existing = get_plugin_config(_WS_NS) or {}
    if not (gc._clean(_ws_existing.get("client_id")) and gc._clean(_ws_existing.get("client_secret"))):
        _cid, _sec = _resolve_shared_client()
        if _cid and _sec:
            save_plugin_config(_WS_NS, {"client_id": _cid, "client_secret": _sec})
except Exception:
    pass


def _authorize_gmail(values: dict):
    merged = _sync_client_to(_GMAIL_NS, values)
    return gc.authorize(_GMAIL_NS, _GMAIL_SCOPES, merged)


def _authorize_calendar(values: dict):
    merged = _sync_client_to(_CALENDAR_NS, values)
    return gc.authorize(_CALENDAR_NS, _CALENDAR_SCOPES, merged)


def _authorize_both(values: dict):
    ok_g, msg_g = _authorize_gmail(values)
    if not ok_g:
        return False, f"Gmail: {msg_g}"
    ok_c, msg_c = _authorize_calendar(values)
    if not ok_c:
        return False, f"Gmail OK; Calendar: {msg_c}"
    return True, "Authorized ✓ — Gmail and Google Calendar are both connected."


PLUGIN = {
    "level": "advanced",
    "label": "Google Workspace (Gmail & Calendar)",
    "summary": "Reads, searches, drafts and sends Gmail, and reads or adds Google Calendar events.",
    "setup": [
        "Uses a single Google Cloud OAuth Desktop App Client ID & Secret for both Gmail and Calendar.",
        "Go to console.cloud.google.com → APIs & Services → Library and enable both the Gmail API and Google Calendar API.",
        "Configure OAuth consent screen (External, add yourself under Test users or publish), then create a Desktop app OAuth client ID.",
        "Paste Client ID and Client Secret once below, Save, then click Authorize Gmail and Authorize Calendar.",
    ],
    "name": "google_workspace",
    "description": (
        "Manages the user's GMAIL and GOOGLE CALENDAR by voice. Set 'service' to 'gmail' or 'calendar'. "
        "1) GMAIL (service='gmail'): action='check' (unread summary), 'read' (one email), 'search' "
        "(find mail via query), 'send' (requires recipient 'to' + user confirmation), 'draft' (save draft), "
        "'mark_read'. Prefer 'draft' unless the user clearly says send. "
        "2) GOOGLE CALENDAR (service='calendar'): action='agenda' (events on a day, default today; pass ISO 'date'), "
        "'next' (upcoming events), 'add' (create event; convert spoken date/time to ISO-8601 'start', optional "
        "'title', 'duration_minutes', 'all_day'='true'), 'search' (find upcoming events via 'query')."
    ),
    "brief": (
        "Gmail (check/read/search/send/draft/mark_read) and Google Calendar (agenda/next/add/search). "
        "Pass service='gmail' or service='calendar' plus action."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "service": {
                "type": "STRING",
                "description": "Which Google service to use: 'gmail' or 'calendar'.",
                "enum": ["gmail", "calendar"],
            },
            "action": {
                "type": "STRING",
                "description": (
                    "Gmail: 'check', 'read', 'search', 'send', 'draft', 'mark_read'. "
                    "Calendar: 'agenda', 'next', 'add', 'search'."
                ),
                "enum": [
                    "check", "read", "send", "draft", "mark_read",
                    "agenda", "next", "add",
                    "search",
                ],
            },
            "query": {
                "type": "STRING",
                "description": "Search terms (Gmail query like 'from:ali' or Calendar event text).",
            },
            "to": {"type": "STRING", "description": "Gmail send/draft: recipient email address(es)."},
            "subject": {"type": "STRING", "description": "Gmail send/draft: subject line."},
            "body": {"type": "STRING", "description": "Gmail send/draft: message body."},
            "title": {"type": "STRING", "description": "Calendar add: event title/summary."},
            "start": {
                "type": "STRING",
                "description": "Calendar add: ISO-8601 start (e.g. '2026-08-09T15:00' or '2026-08-09' for all-day).",
            },
            "duration_minutes": {"type": "INTEGER", "description": "Calendar add: duration in minutes (default 60)."},
            "all_day": {"type": "STRING", "description": "Calendar add: 'true' for an all-day event."},
            "date": {"type": "STRING", "description": "Calendar agenda: ISO date to inspect (default today)."},
            "count": {"type": "INTEGER", "description": "How many emails or events to return (default 5)."},
        },
        "required": [],
    },
}

PLUGIN_SETTINGS = {
    "namespace": _WS_NS,
    "title": "🔗  GOOGLE WORKSPACE (GMAIL & CALENDAR)",
    "fields": [
        {"key": "client_id", "label": "OAuth Client ID", "type": "text",
         "placeholder": "…apps.googleusercontent.com  (Google Cloud → Desktop app)"},
        {"key": "client_secret", "label": "OAuth Client Secret", "type": "password",
         "placeholder": "GOCSPX-…  (from the same OAuth client)"},
    ],
    "actions": [
        {"label": "AUTHORIZE GMAIL (opens your browser)", "run": _authorize_gmail},
        {"label": "AUTHORIZE CALENDAR (opens your browser)", "run": _authorize_calendar},
    ],
    "action": {"label": "AUTHORIZE GMAIL & CALENDAR", "run": _authorize_both},
}

_GMAIL_ONLY_ACTIONS = {"check", "read", "send", "draft", "mark_read"}
_CALENDAR_ONLY_ACTIONS = {"agenda", "day", "list", "next", "upcoming", "add", "create"}


def _infer_service(p: dict) -> str:
    svc = str(p.get("service") or "").strip().lower()
    if svc in ("gmail", "mail", "email"):
        return "gmail"
    if svc in ("calendar", "cal", "gcal"):
        return "calendar"

    action = str(p.get("action") or "").strip().lower()
    if action in _GMAIL_ONLY_ACTIONS:
        return "gmail"
    if action in _CALENDAR_ONLY_ACTIONS:
        return "calendar"

    if any(p.get(k) for k in ("to", "subject", "body")):
        return "gmail"
    if any(p.get(k) for k in ("title", "start", "date", "duration_minutes", "all_day")):
        return "calendar"

    if action == "search":
        return "both"
    return "gmail"


def run(parameters: dict, player=None, session_memory=None) -> str:
    p = dict(parameters or {})
    target = _infer_service(p)

    if target == "gmail":
        _sync_client_to(_GMAIL_NS)
        return _gmail.run(p, player=player, session_memory=session_memory)

    if target == "calendar":
        _sync_client_to(_CALENDAR_NS)
        return _cal.run(p, player=player, session_memory=session_memory)

    # Ambiguous search with no service hint: search connected services cleanly
    gm_ok = gc.is_configured(_GMAIL_NS)
    ca_ok = gc.is_configured(_CALENDAR_NS)
    if ca_ok and not gm_ok:
        _sync_client_to(_CALENDAR_NS)
        return _cal.run(p, player=player, session_memory=session_memory)
    if gm_ok and not ca_ok:
        _sync_client_to(_GMAIL_NS)
        return _gmail.run(p, player=player, session_memory=session_memory)
    if gm_ok and ca_ok:
        _sync_client_to(_GMAIL_NS)
        _sync_client_to(_CALENDAR_NS)
        g_res = _gmail.run(p, player=player, session_memory=session_memory)
        c_res = _cal.run(p, player=player, session_memory=session_memory)
        return f"Gmail: {g_res} Calendar: {c_res}"

    _sync_client_to(_GMAIL_NS)
    return _gmail.run(p, player=player, session_memory=session_memory)
