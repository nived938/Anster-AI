"""core/_pilot_mode_tests.py — Unit tests for JARVIS Pilot Mode."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class PilotModeTests(unittest.TestCase):
    def test_coord_conversion_across_dual_monitors(self):
        from core.pilot_mode import to_virtual_point

        vrect = {"left": 0, "top": 0, "width": 3520, "height": 1080}
        self.assertEqual(to_virtual_point(0, 0, "norm1000", vrect), (0, 0))
        self.assertEqual(to_virtual_point(1000, 1000, "norm1000", vrect), (3519, 1079))
        # Midpoint x=500 -> ~1760 (on primary monitor 0..1920)
        x_mid, y_mid = to_virtual_point(500, 500, "norm1000", vrect)
        self.assertTrue(1750 <= x_mid <= 1770)
        self.assertTrue(535 <= y_mid <= 545)
        # Pixel mode passes straight through
        self.assertEqual(to_virtual_point(2100, 300, "pixels", vrect), (2100, 300))

    def test_model_candidates_starts_with_override_and_gemini_4_live(self):
        from core.pilot_mode import _model_candidates
        cands = _model_candidates("gemini-3.8-live")
        self.assertEqual(cands[0], "models/gemini-3.8-live")
        self.assertIn("models/gemini-4-live", cands)
        self.assertIn("models/gemini-3.1-flash-live-preview", cands)

    def test_tool_declarations_toggle_web_search(self):
        from core.pilot_mode import _tool_declarations
        with_ws = {d["name"] for d in _tool_declarations(True, "norm1000")}
        without_ws = {d["name"] for d in _tool_declarations(False, "norm1000")}
        self.assertIn("web_search", with_ws)
        self.assertNotIn("web_search", without_ws)
        for core_tool in ("look", "click", "type_text", "press", "scroll", "drag", "open_app", "focus_app", "ask_user", "done"):
            self.assertIn(core_tool, with_ws)

    def test_execute_tool_web_search_pause_done_and_self_guard(self):
        from core.pilot_mode import PilotController, PilotConfig
        from core import screen_verify

        pc = PilotController()
        pc._cfg = PilotConfig(enable_web_search=True, coord_space="norm1000", max_steps=10)
        pc._running = True

        # web_search wraps results in UNTRUSTED markers
        with patch("core.pilot_mode._web_search_text", return_value="<<<UNTRUSTED source=web>>>ok<<<END UNTRUSTED>>>"):
            res_ws = pc.execute_tool("web_search", {"query": "tata punch specs"})
            self.assertTrue(res_ws["ok"])
            self.assertIn("UNTRUSTED", res_ws["results"])

        # type_text refuses when JARVIS itself has focus
        with patch("core.screen_verify.foreground_info", return_value=("JARVIS — MARK LX", 1234)), \
             patch("core.screen_verify.is_self_window", return_value=True):
            res_t = pc.execute_tool("type_text", {"text": "hello"})
            self.assertFalse(res_t["ok"])
            self.assertIn("jarvis", res_t["error"].lower())

        # click verifies before/after across monitors
        from PIL import Image
        s_b = screen_verify.snapshot(label="pb", image=Image.new("RGB", (64, 64), (10, 10, 10)), window_title="App", pid=5)
        s_a = screen_verify.snapshot(label="pa", image=Image.new("RGB", (64, 64), (200, 200, 200)), window_title="App", pid=5)
        with patch("core.screen_verify.snapshot", return_value=s_b), \
             patch("core.screen_verify.wait_for_change", return_value=(s_a, 190.0)), \
             patch("core.screen_verify.virtual_rect", return_value={"left": 0, "top": 0, "width": 3520, "height": 1080}), \
             patch("core.screen_verify.monitor_for_point", return_value=2), \
             patch("core.screenact.click", return_value=SimpleNamespace(ok=True)):
            res_c = pc.execute_tool("click", {"x": 800, "y": 500, "label": "Next"})
            self.assertTrue(res_c["ok"])
            self.assertTrue(res_c["verified"])
            self.assertEqual(res_c["monitor"], 2)

        # ask_user pauses
        res_ask = pc.execute_tool("ask_user", {"question": "Please sign in"})
        self.assertTrue(res_ask["ok"])
        self.assertTrue(pc.status().paused)
        res_blocked = pc.execute_tool("press", {"keys": "enter"})
        self.assertFalse(res_blocked["ok"])

        # done stops
        res_done = pc.execute_tool("done", {"summary": "Finished."})
        self.assertTrue(res_done["done"])
        self.assertTrue(pc._stop_ev.is_set())

    def test_plugin_interface_and_settings_schema(self):
        from plugins import pilot_mode as pm
        self.assertEqual(pm.PLUGIN["name"], "pilot_mode")
        self.assertEqual(pm.PLUGIN_SETTINGS["namespace"], "pilot_mode")
        r_status = pm.run({"action": "status"}, player=None)
        self.assertIn("status=done", r_status)
        r_stop = pm.run({"action": "stop"}, player=None)
        self.assertIn("status=done", r_stop)


if __name__ == "__main__":
    unittest.main()
