"""core/_ai_photo_studio_tests.py — Tests for ai_photo_studio plugin."""
from __future__ import annotations

import base64
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _fake_png(color=(20, 120, 220)) -> bytes:
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (128, 128), color).save(buf, format="PNG")
    return buf.getvalue()


class AIPhotoStudioTests(unittest.TestCase):
    def setUp(self):
        from plugins import ai_photo_studio as aps
        aps._cooldown.clear()
        aps._state["current_path"] = ""
        aps._state["current_title"] = ""
        aps._state["history"].clear()

    def test_plugin_settings_schema_present(self):
        from plugins import ai_photo_studio as aps
        self.assertEqual(aps.PLUGIN_SETTINGS["namespace"], "ai_photo_studio")
        keys = {f["key"] for f in aps.PLUGIN_SETTINGS["fields"]}
        for required in ("provider", "cloudflare_url", "cloudflare_api_key", "gemini_image_model", "auto_discover_models", "save_folder", "show_before_after"):
            self.assertIn(required, keys)

    def test_capture_hud_and_edit_current_and_undo(self):
        from plugins import ai_photo_studio as aps
        from core.headless import HeadlessPlayer

        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "cam.jpg"
            src.write_bytes(_fake_png((40, 80, 120)))
            ai_bytes = _fake_png((200, 40, 60))
            p = HeadlessPlayer()

            with patch.object(aps, "_capture_webcam_photo", return_value=(src, "")):
                r1 = aps.run({"action": "capture_hud"}, player=p)
                self.assertIn("status=done", r1)
                self.assertIn("ready_for_edit=true", r1)
                self.assertEqual(aps._state["current_path"], str(src))

            with patch.object(aps, "_generate_or_edit", return_value=(ai_bytes, "image/png", "gemini:gemini-3.1-flash-image", True, "")), \
                 patch.object(aps, "_save_dir", return_value=Path(td)):
                r2 = aps.run({"action": "edit_current", "prompt": "change background to christmas theme and add a hat to my head"}, player=p)
                self.assertIn("status=done", r2)
                self.assertIn("direct_edit=true", r2)
                self.assertNotEqual(aps._state["current_path"], str(src))

            r_undo = aps.run({"action": "undo"}, player=p)
            self.assertIn("status=done", r_undo)
            self.assertEqual(aps._state["current_path"], str(src))

    def test_capture_and_ai_falls_back_to_original_hud_on_provider_error(self):
        from plugins import ai_photo_studio as aps
        from core.headless import HeadlessPlayer

        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "cam.jpg"
            src.write_bytes(_fake_png((40, 80, 120)))
            p = HeadlessPlayer()

            with patch.object(aps, "_capture_webcam_photo", return_value=(src, "")), \
                 patch.object(aps, "_generate_or_edit", return_value=(None, "", "", False, "429 quota")):
                r = aps.run({"action": "capture_and_ai"}, player=p)
                self.assertIn("status=failed", r)
                self.assertIn("shown_original=true", r)

    def test_gemini_image_model_fallback_skips_429_and_uses_next(self):
        from plugins import ai_photo_studio as aps

        img_data = _fake_png((10, 200, 100))
        calls = []

        class _FakeModels:
            def list(self):
                return [
                    SimpleNamespace(name="models/gemini-3.1-flash-image", supported_actions=["generateContent"]),
                    SimpleNamespace(name="models/gemini-2.5-flash-image", supported_actions=["generateContent"]),
                ]

            def generate_content(self, model, contents, config):
                calls.append(model)
                if model == "gemini-3.1-flash-image":
                    raise RuntimeError("429 RESOURCE_EXHAUSTED quota")
                part = SimpleNamespace(inline_data=SimpleNamespace(data=img_data, mime_type="image/png"))
                return SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))])

        fake_client = SimpleNamespace(models=_FakeModels())
        with patch("core.gemini.api_key", return_value="test-key"), \
             patch("core.gemini.client", return_value=fake_client):
            data, mime, used, errs = aps._call_gemini_image("a glowing reactor")
            self.assertEqual(used, "gemini-2.5-flash-image")
            self.assertEqual(mime, "image/png")
            self.assertEqual(data, img_data)
            self.assertEqual(calls[:2], ["gemini-3.1-flash-image", "gemini-2.5-flash-image"])
            self.assertTrue(aps._cooling("gemini-3.1-flash-image"))

    def test_cloudflare_handles_raw_bytes_and_deprecated_5028(self):
        from plugins import ai_photo_studio as aps

        png = _fake_png((255, 180, 0))
        ok_resp = SimpleNamespace(
            status_code=200,
            headers={"Content-Type": "image/jpeg", "X-Image-Edit": "true"},
            content=png,
            text="",
        )
        with patch.object(aps, "_cloudflare_configured", return_value=("https://example.workers.dev/", "secret")), \
             patch("requests.post", return_value=ok_resp):
            data, mime, err, edited = aps._call_cloudflare("robot")
            self.assertEqual(data, png)
            self.assertEqual(mime, "image/jpeg")
            self.assertEqual(err, "")
            self.assertTrue(edited)

        # Base64 JSON response variant
        b64_resp = SimpleNamespace(
            status_code=200,
            headers={"Content-Type": "application/json"},
            content=b'{"image": "x"}',
            text='{"image": "x"}',
            json=lambda: {"image": base64.b64encode(png).decode("ascii"), "edited": True},
        )
        with patch.object(aps, "_cloudflare_configured", return_value=("https://example.workers.dev/", "secret")), \
             patch("requests.post", return_value=b64_resp):
            data2, mime2, err2, edited2 = aps._call_cloudflare("robot")
            self.assertEqual(data2, png)
            self.assertEqual(err2, "")
            self.assertTrue(edited2)

        # Deprecated model error surfaces clear fix hint
        dep_resp = SimpleNamespace(
            status_code=500,
            headers={"Content-Type": "application/json"},
            content=b"",
            text='{"details":"5028: @cf/stabilityai/stable-diffusion-xl-base-1.0 was deprecated"}',
        )
        with patch.object(aps, "_cloudflare_configured", return_value=("https://example.workers.dev/", "secret")), \
             patch("requests.post", return_value=dep_resp):
            data3, _m3, err3, edited3 = aps._call_cloudflare("robot")
            self.assertIsNone(data3)
            self.assertFalse(edited3)
            self.assertIn("flux-2-dev", err3)


if __name__ == "__main__":
    unittest.main()
