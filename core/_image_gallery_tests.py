"""core/_image_gallery_tests.py — Tests for multi-image HUD gallery & image_viewer."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _make_png(path: Path, color: tuple[int, int, int]) -> Path:
    from PIL import Image
    img = Image.new("RGB", (240, 160), color)
    img.save(path, format="PNG")
    return path


class ImageViewerActionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.paths = [
            _make_png(self.dir / f"img_{i}.png", (30 * i, 120, 200 - 20 * i))
            for i in range(1, 7)
        ]

    def tearDown(self):
        from actions import image_viewer
        image_viewer.image_viewer({"action": "close"}, player=None)
        self._tmp.cleanup()

    def test_open_disk_folder_shows_more_than_three_images(self):
        from actions.image_viewer import image_viewer
        from core.headless import HeadlessPlayer

        p = HeadlessPlayer()
        res = image_viewer({"action": "open_disk", "folder": str(self.dir)}, player=p)
        self.assertIn("status=done", res)
        self.assertIn("mode=gallery", res)
        self.assertIn("count=6", res)
        self.assertEqual(len(p.images), 6)
        self.assertIsNone(p.selected_image)

    def test_select_next_prev_gallery_close(self):
        from actions.image_viewer import image_viewer
        from core.headless import HeadlessPlayer

        p = HeadlessPlayer()
        image_viewer({"action": "open_disk", "paths": [str(x) for x in self.paths]}, player=p)

        r_sel = image_viewer({"action": "select", "index": 3}, player=p)
        self.assertIn("status=done", r_sel)
        self.assertIn("mode=focus", r_sel)
        self.assertIn("selected=3", r_sel)
        self.assertEqual(p.selected_image, 2)

        r_next = image_viewer({"action": "next"}, player=p)
        self.assertIn("selected=4", r_next)
        r_prev = image_viewer({"action": "prev"}, player=p)
        self.assertIn("selected=3", r_prev)

        r_gal = image_viewer({"action": "gallery"}, player=p)
        self.assertIn("mode=gallery", r_gal)
        self.assertIsNone(p.selected_image)

        r_close = image_viewer({"action": "close"}, player=p)
        self.assertIn("closed=true", r_close)

    def test_open_url_gallery_and_select_by_title(self):
        from actions.image_viewer import image_viewer
        from core.headless import HeadlessPlayer

        p = HeadlessPlayer()
        urls = [
            "https://example.com/alpha.png",
            "https://example.com/beta.jpg",
            "https://example.com/gamma.webp",
            "https://example.com/delta.png",
        ]
        res = image_viewer({"action": "open_url", "urls": urls}, player=p)
        self.assertIn("status=done", res)
        self.assertIn("count=4", res)
        self.assertIn("mode=gallery", res)

        r_pick = image_viewer({"action": "select", "title": "gamma"}, player=p)
        self.assertIn("selected=3", r_pick)

    def test_handles_player_none_and_bad_inputs(self):
        from actions.image_viewer import image_viewer

        res_none = image_viewer({"action": "open_disk", "folder": str(self.dir)}, player=None)
        self.assertIn("status=done", res_none)
        self.assertIn("status=failed", image_viewer({"action": "open_disk", "folder": str(self.dir / "nope")}, player=None))
        self.assertIn("status=failed", image_viewer({"action": "open_url", "urls": ["not-a-url"]}, player=None))
        self.assertIn("status=failed", image_viewer({}, player=None))

    def test_action_loader_discovers_new_tools(self):
        from core import action_loader
        reg = action_loader.discover_actions(ROOT / "actions")
        names = set(reg.names()) if hasattr(reg, "names") else {d["name"] for d in reg.declarations()}
        self.assertIn("image_viewer", names)
        self.assertIn("screen_job", names)


class ImageGalleryWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PyQt6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.paths = [
            _make_png(self.dir / f"pic_{i}.png", (20 * i, 150, 220 - 15 * i))
            for i in range(1, 7)
        ]

    def tearDown(self):
        self._tmp.cleanup()

    def test_gallery_renders_six_cards_and_focuses_single(self):
        from gui.image_gallery import ImageGalleryWidget

        w = ImageGalleryWidget()
        w.resize(840, 520)
        items = [
            {"source": str(p), "title": f"Shot {i + 1}", "origin": "DISK"}
            for i, p in enumerate(self.paths)
        ]
        w.set_images(items, title="TEST GALLERY")
        self.app.processEvents()

        self.assertEqual(w.state()["mode"], "gallery")
        self.assertEqual(w.state()["count"], 6)
        self.assertEqual(len(w._cards), 6)
        self.assertEqual(len(w._pixmaps), 6)

        # Select one image -> single focus view
        self.assertTrue(w.select_index(2))
        self.app.processEvents()
        self.assertEqual(w.state()["mode"], "focus")
        self.assertEqual(w.state()["selected"], 3)
        self.assertFalse(w._focus_img.pixmap().isNull())

        # Back to gallery
        w.show_gallery()
        self.assertEqual(w.state()["mode"], "gallery")

        # String 1-based selection works too
        self.assertTrue(w.select_target("5"))
        self.assertEqual(w.state()["selected"], 5)

        # Clear empties cleanly
        w.clear()
        self.assertEqual(w.state()["count"], 0)
        self.assertEqual(len(w._cards), 0)
        w.close()


if __name__ == "__main__":
    unittest.main()
