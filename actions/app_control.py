"""actions/app_control.py — inspect and operate controls inside desktop apps."""
from __future__ import annotations

from core import confirm, gemini, phonegate, uiact


def _pick_control(app: str, target: str, rows: list[dict]) -> dict | None:
    if not rows:
        return None
    needle = (target or "").strip().casefold()
    # Exact/substring match first (zero LLM latency).
    for r in rows:
        if needle and needle == r["name"].casefold():
            return r
    for r in rows:
        if needle and needle in r["name"].casefold():
            return r
    lines = uiact.format_controls(rows[:60])
    prompt = (
        f'The user asked a voice assistant to act on a control inside the app "{app}".\n'
        f"The user's words for the control: {target!r}\n"
        f"Controls in that window, one per line (#id role 'name' ...):\n{lines}\n"
        'Which ONE control did the user mean? Reply with JSON only: {"id": <number>} or {"id": -1}.'
    )
    ans = gemini.as_json(prompt, tier=gemini.FAST, default=None)
    if isinstance(ans, dict):
        cid = ans.get("id")
        for r in rows:
            if r["id"] == cid:
                return r
    return None


def _is_risky(app: str, title: str, ctrl: dict) -> tuple[bool, str]:
    name = ctrl.get("name", "")
    role = ctrl.get("role", "")
    low = name.casefold()
    obvious = ("send", "delete", "remove", "buy", "pay", "purchase", "order", "submit", "publish", "format")
    if any(w in low for w in obvious):
        return True, f"Press '{name}' in {app}"
    prompt = (
        f'A voice assistant is about to press "{name}" ({role}) inside "{app}" (window: {title!r}).\n'
        "Would pressing it do something irreversible or act externally (send, post, buy, pay, delete, submit, call)?\n"
        'Reply with JSON only: {"risky": true or false, "what": "<short description>"}'
    )
    ans = gemini.as_json(prompt, tier=gemini.FAST, default=None)
    if isinstance(ans, dict) and ans.get("risky"):
        return True, str(ans.get("what") or f"Press '{name}' in {app}")
    return False, f"Press '{name}' in {app}"


def app_control(parameters: dict, player=None, **_kw) -> str:
    params = parameters or {}
    action = str(params.get("action") or "list").strip().lower()
    app = str(params.get("app") or "").strip()
    target = str(params.get("target") or "").strip()
    text = str(params.get("text") or "").strip()

    if not uiact.available():
        return "App UI automation is not available on this system (requires pywinauto on Windows)."

    title, rows = uiact.list_controls(app, limit=80)
    if not title:
        return f"Could not find a visible window for '{app or 'active app'}'."
    if action == "list":
        if not rows:
            return f"Window '{title}' exposed no accessible controls."
        return f"Controls in '{title}':\n" + uiact.format_controls(rows[:40])

    if not target:
        return "Please specify which control to act on."
    ctrl = _pick_control(app or title, target, rows)
    if ctrl is None:
        return f"Could not find a control matching '{target}' in '{title}'."
    if action == "read":
        return f"{ctrl['name']}: {uiact.act(ctrl['ref'], 'read')}"

    def _do() -> str:
        res = uiact.act(ctrl["ref"], action, text=text)
        return f"Done: {res} '{ctrl['name']}' in '{title}'."

    if action in ("press", "click", "invoke", "toggle", "type", "set_value", "select"):
        risky, desc = _is_risky(app or title, title, ctrl)
        if risky:
            chat = phonegate.active()
            if chat is not None:
                return phonegate.ask(chat, desc, f"{ctrl['role']} '{ctrl['name']}' in {title}", _do, tool="app_control", action=action)
            return confirm.request("app_control", desc, f"{ctrl['role']} '{ctrl['name']}' in {title}", _do)
    try:
        return _do()
    except Exception as e:
        return f"Could not {action} '{ctrl['name']}': {e}"


TOOL = {
    "name": "app_control",
    "description": (
        "Inspect and operate buttons, checkboxes, menus, tabs, and text fields inside a running desktop app "
        "by meaning using OS accessibility (Windows UIA). Risky buttons ask for confirmation first."
    ),
    "brief": "Read, press, toggle, or type into controls inside running apps.",
    "tier": "extra",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "app": {"type": "STRING", "description": "App or window title fragment."},
            "action": {
                "type": "STRING",
                "enum": ["list", "read", "press", "toggle", "type", "select", "set_value"],
                "description": "What to do (default 'list').",
            },
            "target": {"type": "STRING", "description": "Control name or description."},
            "text": {"type": "STRING", "description": "Text for type/set_value/select."},
        },
        "required": ["app"],
    },
    "handler": app_control,
}
