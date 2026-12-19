"""End-to-end smoke test: action/plugin discovery, safety rules, branding check,
and offscreen Qt instantiation of every new settings overlay.
Run: python -m core._plugins_smoke_tests
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.action_loader import discover_actions
from core.plugin_loader import discover_plugins

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


acts = discover_actions(ROOT / "actions", logger=lambda _m: None)
check("all 5 new actions discovered", {"action_history", "app_control", "assistant_help", "call_me", "world_time"}.issubset(acts.names()))

regs = discover_plugins(ROOT / "plugins", acts.names(), logger=lambda _m: None)
ui_list = regs.list_for_ui()
broken = [p for p in ui_list if not p["valid"] and not p.get("is_user") and not p.get("builtin")]
check("all bundled plugins valid (0 broken)", len(broken) == 0, str([(b["file"], b["error"]) for b in broken]))
check("40 bundled plugins discovered", len([p for p in ui_list if not p.get("is_user")]) >= 40, str(len(ui_list)))

# Verify every bundled plugin defaults to OFF when no user toggle is saved
default_on = [r.name for r in regs._all_records if r.valid and r.default_enabled]
check("all bundled plugins default to OFF when unconfigured", len(default_on) == 0, str(default_on))

# Static rule check: no top-level Qt widget imports in actions/ or plugins/
import ast as _ast
qt_bad = []
for sub in ("actions", "plugins"):
    for py in (ROOT / sub).glob("*.py"):
        if py.name.startswith("_"):
            continue
        tree = _ast.parse(py.read_text(encoding="utf-8", errors="replace"), filename=str(py))
        for node in tree.body:
            if isinstance(node, _ast.Import):
                for a in node.names:
                    if a.name.startswith(("PyQt6.QtWidgets", "PyQt6.QtGui")):
                        qt_bad.append(f"{sub}/{py.name}")
            elif isinstance(node, _ast.ImportFrom) and (node.module or "").startswith(("PyQt6.QtWidgets", "PyQt6.QtGui")):
                qt_bad.append(f"{sub}/{py.name}")
check("no top-level Qt widget imports in actions/ or plugins/", len(qt_bad) == 0, str(qt_bad))

# Branding check on newly added files (never rename JARVIS to Torvis)
brand_hits = []
check_dirs = [ROOT / "actions", ROOT / "plugins", ROOT / "gui", ROOT / "manual", ROOT / "plugin_kit", ROOT / "core" / "phoneapp", ROOT / "core" / "connected_apps"]
for d in check_dirs:
    for py in d.rglob("*"):
        if py.is_file() and py.suffix in (".py", ".md", ".json"):
            if py.name in ("_plugins_smoke_tests.py", "_whatsapp_core.py"):
                continue
            txt = py.read_text(encoding="utf-8", errors="replace")
            if re.search(r"\b(heytorvis|relay\.heytorvis|hey_torvis)\b", txt, re.I):
                brand_hits.append(str(py.relative_to(ROOT)))
check("no Torvis relay/wake references in new code", len(brand_hits) == 0, str(brand_hits))

# Test offscreen Qt instantiation of every new overlay
from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication([])
from gui.apps_panel import AppsPanelOverlay
from gui.cloud_panel import CloudPanelOverlay
from gui.first_steps_panel import FirstStepsOverlay
from gui.guide_panel import GuidePanelOverlay
from gui.overlays import PluginManagerOverlay, PluginSettingsOverlay
from core.connected_apps import registry as _mcp_reg
_secs = regs.settings_schemas()
_total_f = sum(len([f for f in (s.get("fields") or []) if isinstance(f, dict) and f.get("key")]) for s in _secs)
check("full PLUGIN_SETTINGS loaded (>=20 sections, >=100 fields)", len(_secs) >= 20 and _total_f >= 100, f"{len(_secs)}/{_total_f}")
_canva_hits = _mcp_reg.search_curated("canva")
check("MCP catalog finds official Canva", any(h["title"] == "Canva" and h["trust"] == "official" for h in _canva_hits))
from gui.phone_control_panel import PhoneControlOverlay
from gui.phone_wizard import PhoneWizardOverlay
from gui.remote_panel import RemoteModeOverlay

for cls, args in [
    (PhoneWizardOverlay, ()),
    (PhoneControlOverlay, ()),
    (RemoteModeOverlay, ()),
    (CloudPanelOverlay, ()),
    (AppsPanelOverlay, ()),
    (FirstStepsOverlay, ()),
    (GuidePanelOverlay, ()),
    (PluginManagerOverlay, (ui_list,)),
    (PluginSettingsOverlay, (_secs,)),
]:
    w = cls(*args)
    check(f"UI overlay instantiates: {cls.__name__}", w is not None and w.width() > 100)
    w.close()

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
