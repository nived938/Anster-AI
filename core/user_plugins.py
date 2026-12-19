"""core/user_plugins.py — SHA-256 approved user-supplied plugins under user_plugins/.

Safety invariants:
  - Only valid UTF-8 .py files <= 512 KB with [A-Za-z0-9_] filenames are accepted.
  - Files start OFF and do NOT run until explicitly approved by the user.
  - Changing a file after approval invalidates its hash and blocks execution until REVIEW.
  - User plugins cannot shadow a built-in tool or bundled plugin name.
"""
from __future__ import annotations

import ast
import hashlib
import re
from pathlib import Path

from core.paths import user_plugins_dir
from memory.config_manager import get_user_plugins_state, save_user_plugins_state

MAX_BYTES = 512 * 1024
_NAME_RE = re.compile(r"^[A-Za-z0-9_]+\.py$")


def folder() -> Path:
    d = user_plugins_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_file(path: Path, taken_names: set[str] | None = None) -> dict:
    """Validate a candidate .py plugin or _helper.py without executing it."""
    if path.suffix.lower() != ".py":
        return {"ok": False, "error": "only .py files can be added"}
    if not _NAME_RE.match(path.name):
        return {"ok": False, "error": "filename may only use letters, digits, and _"}
    try:
        raw = path.read_bytes()
    except OSError as e:
        return {"ok": False, "error": str(e)}
    if len(raw) > MAX_BYTES:
        return {"ok": False, "error": "file is larger than 512 KB"}
    try:
        src = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"ok": False, "error": "file is not valid UTF-8 text"}
    try:
        tree = ast.parse(src, filename=path.name)
    except SyntaxError as e:
        return {"ok": False, "error": f"Python syntax error on line {e.lineno}"}
    if path.name.startswith("_"):
        return {"ok": True, "helper": True, "name": path.stem, "sha256": hashlib.sha256(raw).hexdigest()}

    plugin_dict = None
    has_run = False
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "PLUGIN":
                    try:
                        plugin_dict = ast.literal_eval(node.value)
                    except Exception:
                        return {"ok": False, "error": "PLUGIN must be a plain literal dict"}
        elif isinstance(node, ast.FunctionDef) and node.name == "run":
            has_run = True
    if not isinstance(plugin_dict, dict) or not plugin_dict.get("name") or not plugin_dict.get("description"):
        return {"ok": False, "error": "needs a PLUGIN dict with 'name' and 'description'"}
    if not has_run:
        return {"ok": False, "error": "needs a def run(parameters, ...) function"}
    name = str(plugin_dict["name"]).strip()
    if taken_names and name in taken_names:
        return {"ok": False, "error": f"the name '{name}' is already used by another tool or plugin"}
    return {
        "ok": True,
        "helper": False,
        "name": name,
        "label": str(plugin_dict.get("label") or name),
        "summary": str(plugin_dict.get("summary") or plugin_dict["description"])[:160],
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def approve(src_path: Path, taken_names: set[str] | None = None) -> dict:
    info = validate_file(src_path, taken_names=taken_names)
    if not info.get("ok"):
        return info
    dest = folder() / src_path.name
    if src_path.resolve() != dest.resolve():
        dest.write_bytes(src_path.read_bytes())
    st = get_user_plugins_state()
    approved = dict(st.get("approved") or {})
    approved[dest.name] = info["sha256"]
    st["approved"] = approved
    save_user_plugins_state(st)
    return {**info, "file": dest.name, "path": str(dest)}


def status_list(taken_names: set[str] | None = None) -> list[dict]:
    st = get_user_plugins_state()
    approved = dict(st.get("approved") or {})
    out: list[dict] = []
    for p in sorted(folder().glob("*.py"), key=lambda x: x.name):
        digest = sha256_file(p)
        exp = approved.get(p.name)
        if not exp:
            state = "new"
        elif exp != digest:
            state = "changed"
        else:
            state = "approved"
        val = validate_file(p, taken_names=None)
        out.append({
            "file": p.name,
            "path": str(p),
            "helper": p.name.startswith("_"),
            "name": val.get("name", p.stem),
            "label": val.get("label", p.stem),
            "summary": val.get("summary", ""),
            "state": state,
            "valid": bool(val.get("ok")),
            "error": val.get("error", ""),
        })
    return out


def is_approved(path: Path) -> bool:
    st = get_user_plugins_state()
    approved = st.get("approved") or {}
    expected = approved.get(path.name)
    return bool(expected and expected == sha256_file(path))


def remove(filename: str) -> bool:
    p = folder() / Path(filename).name
    if not p.is_file():
        return False
    try:
        from send2trash import send2trash
        send2trash(str(p))
    except Exception:
        p.unlink()
    st = get_user_plugins_state()
    approved = dict(st.get("approved") or {})
    approved.pop(p.name, None)
    st["approved"] = approved
    save_user_plugins_state(st)
    return True
