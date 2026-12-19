"""core/connected_apps/agent.py — executes user requests against connected MCP apps."""
from __future__ import annotations

import json
import threading

from core import confirm, gemini, phonegate
from core.connected_apps import runtime, service, store

_MUTATING_HINTS = ("create", "delete", "remove", "update", "write", "send", "post", "edit", "archive", "close")
_lock = threading.Lock()
_stop = threading.Event()


def stop(app: str = "") -> str:
    _stop.set()
    return f"Stopped{' ' + app if app else ''} task."


def start(app_name: str, task: str, say=None) -> str:
    """Run a connected-app request in the background, speaking the result when ready."""
    def _work() -> None:
        res = run_request(app_name, task)
        if callable(say):
            try:
                say(res)
            except Exception:
                pass
    threading.Thread(target=_work, name=f"mcp-{app_name[:12]}", daemon=True).start()
    return f"Working on it in {app_name}."


def run_request(app_name: str, request: str) -> str:
    _stop.clear()
    key, entry = service.find_app(app_name)
    if not key or not entry:
        return f"No connected app named '{app_name}' found. Open Setup -> Connected Apps to add it."
    tools = entry.get("tools") or []
    if not tools:
        res = service.connect(key)
        if not res.get("ok"):
            return f"Could not connect to {entry.get('title', key)}: {res.get('error', '')}"
        entry = store.get(key) or entry
        tools = entry.get("tools") or []
    if not tools:
        return f"{entry.get('title', key)} exposes no tools."

    catalog = "\n".join(
        f"- {t['name']}: {(t.get('description') or '')[:120]} schema={json.dumps(t.get('inputSchema') or {})[:160]}"
        for t in tools[:30]
    )
    prompt = (
        f"You are calling one MCP tool on '{entry.get('title', key)}'.\n"
        f"User request: {request}\n"
        f"Available tools:\n{catalog}\n"
        'Return JSON only: {"tool": "<name>", "arguments": {...}}'
    )
    plan = gemini.as_json(prompt, tier=gemini.FAST, default=None)
    if not isinstance(plan, dict) or not plan.get("tool"):
        return f"Could not pick a tool on {entry.get('title', key)} for that request."
    tname = str(plan["tool"])
    args = plan.get("arguments") if isinstance(plan.get("arguments"), dict) else {}
    tok = store.reveal_secret(key, "token")

    def _exec() -> str:
        out = runtime.call_tool(entry, tname, args, bearer_token=tok)
        return f"{entry.get('title', key)} ({tname}): {out[:1200]}"

    always = set(entry.get("always") or [])
    mutating = any(h in tname.casefold() for h in _MUTATING_HINTS)
    if mutating and tname not in always:
        title = f"{entry.get('title', key)}: {tname}"
        chat = phonegate.active()
        if chat is not None:
            return phonegate.ask(chat, title, json.dumps(args)[:200], _exec, tool="connected_apps", action=tname)
        return confirm.request("connected_apps", title, json.dumps(args)[:200], _exec)
    return _exec()
