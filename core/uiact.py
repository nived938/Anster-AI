"""core/uiact.py — OS accessibility control inspection and interaction.

Windows uses pywinauto (UIA backend); Linux falls back to pyatspi when present.
Used by actions/app_control.py to inspect and operate controls inside an app.
"""
from __future__ import annotations

import platform
from typing import Any

_OS = platform.system()


def available() -> bool:
    if _OS == "Windows":
        try:
            import pywinauto  # noqa: F401
            return True
        except Exception:
            return False
    if _OS == "Linux":
        try:
            import pyatspi  # noqa: F401
            return True
        except Exception:
            return False
    return False


def _win_window(app: str):
    from pywinauto import Desktop
    needle = (app or "").strip().casefold()
    desk = Desktop(backend="uia")
    wins = desk.windows()
    for w in wins:
        try:
            title = (w.window_text() or "").strip()
            if needle and needle in title.casefold():
                return w, title
        except Exception:
            continue
    for w in wins:
        try:
            if w.is_visible() and (w.window_text() or "").strip():
                return w, w.window_text().strip()
        except Exception:
            continue
    return None, ""


def list_controls(app: str = "", limit: int = 80) -> tuple[str, list[dict]]:
    """Return (window_title, list of {id, role, name, value, enabled, ref})."""
    if _OS != "Windows":
        return "", []
    win, title = _win_window(app)
    if win is None:
        return "", []
    rows: list[dict] = []
    try:
        descendants = win.descendants()
    except Exception:
        return title, []
    idx = 0
    for ctrl in descendants:
        if idx >= limit:
            break
        try:
            ei = ctrl.element_info
            role = str(getattr(ei, "control_type", "") or "").strip()
            name = str(getattr(ei, "name", "") or "").strip()
            if not name and role not in ("Edit", "ComboBox", "Slider", "CheckBox"):
                continue
            enabled = bool(ctrl.is_enabled())
            val = ""
            try:
                if role in ("Edit", "Document", "ComboBox", "Text"):
                    val = str(ctrl.window_text() or "")[:80]
            except Exception:
                pass
            rows.append({
                "id": idx,
                "role": role,
                "name": name[:100],
                "value": val,
                "enabled": enabled,
                "ref": ctrl,
            })
            idx += 1
        except Exception:
            continue
    return title, rows


def format_controls(rows: list[dict]) -> str:
    lines = []
    for r in rows:
        extra = f" val={r['value']!r}" if r.get("value") else ""
        dis = " [disabled]" if not r.get("enabled", True) else ""
        lines.append(f"#{r['id']} {r['role']} '{r['name']}'{extra}{dis}")
    return "\n".join(lines)


def act(ctrl_ref: Any, action: str, text: str = "") -> str:
    """Perform an accessibility action on a control returned by list_controls."""
    a = (action or "press").strip().lower()
    if a in ("read",):
        try:
            return str(ctrl_ref.window_text() or "")
        except Exception:
            return ""
    if a in ("press", "click", "invoke"):
        try:
            ctrl_ref.invoke()
            return "pressed"
        except Exception:
            ctrl_ref.click_input()
            return "clicked"
    if a == "toggle":
        try:
            ctrl_ref.toggle()
            return "toggled"
        except Exception:
            ctrl_ref.click_input()
            return "toggled"
    if a in ("type", "set_value"):
        try:
            ctrl_ref.set_edit_text(str(text))
        except Exception:
            ctrl_ref.click_input()
            ctrl_ref.type_keys(str(text), with_spaces=True)
        return "updated"
    if a == "select":
        try:
            ctrl_ref.select(str(text))
        except Exception:
            ctrl_ref.click_input()
        return "selected"
    raise ValueError(f"unsupported ui action: {action}")
