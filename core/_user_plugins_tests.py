"""Tests for core/user_plugins.py (SHA-256 pinning, tamper block, AST checks) & plugin_libs.
Run: python -m core._user_plugins_tests
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import plugin_libs, user_plugins

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    bad_ext = root / "tool.txt"
    bad_ext.write_text("hi", encoding="utf-8")
    check("rejects non-.py", user_plugins.validate_file(bad_ext)["ok"] is False)

    bad_syn = root / "bad_syn.py"
    bad_syn.write_text("def broken(:\n", encoding="utf-8")
    check("rejects syntax error", user_plugins.validate_file(bad_syn)["ok"] is False)

    good = root / "sample_ok.py"
    good.write_text(
        'PLUGIN = {"name": "sample_ok", "description": "test tool", "parameters": {"type": "OBJECT", "properties": {}}}\n'
        'def run(parameters, player=None, session_memory=None):\n    return "ok"\n',
        encoding="utf-8",
    )
    check("validates good plugin", user_plugins.validate_file(good)["ok"] is True)
    check("rejects taken name", user_plugins.validate_file(good, taken_names={"sample_ok"})["ok"] is False)

    orig_folder = user_plugins.folder
    orig_get = user_plugins.get_user_plugins_state
    orig_save = user_plugins.save_user_plugins_state
    mem_state = {}
    up_dir = root / "user_plugins"
    up_dir.mkdir()
    user_plugins.folder = lambda: up_dir
    user_plugins.get_user_plugins_state = lambda: dict(mem_state)
    user_plugins.save_user_plugins_state = lambda s: (mem_state.clear(), mem_state.update(s))
    try:
        res = user_plugins.approve(good)
        check("approve pins sha256", res.get("ok") is True and user_plugins.is_approved(up_dir / "sample_ok.py"))
        # Tamper after approval
        (up_dir / "sample_ok.py").write_text(good.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
        check("tamper invalidates approval", user_plugins.is_approved(up_dir / "sample_ok.py") is False)
        check("remove cleans state", user_plugins.remove("sample_ok.py") is True and not (up_dir / "sample_ok.py").exists())
    finally:
        user_plugins.folder = orig_folder
        user_plugins.get_user_plugins_state = orig_get
        user_plugins.save_user_plugins_state = orig_save

check("plugin_libs rejects invalid name", plugin_libs.plan("../evil")["ok"] is False)

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
