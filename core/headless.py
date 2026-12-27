"""core/headless.py — safe player shim when tools run without the desktop HUD."""
from __future__ import annotations


import sys
from pathlib import Path


def command(module_or_action: str, *args: str) -> list[str]:
    """Build a safe subprocess argv running a JARVIS module from source or frozen."""
    if getattr(sys, "frozen", False):
        return [sys.executable, "--headless", str(module_or_action), *[str(a) for a in args]]
    root = Path(__file__).resolve().parent.parent
    return [sys.executable, str(root / "main.py"), "--headless", str(module_or_action), *[str(a) for a in args]]


class HeadlessPlayer:
    muted = True
    current_file = None
    assistant_name = "JARVIS"

    def __init__(self, log=None):
        self._log = log or (lambda msg: print(msg))
        self.messages: list[str] = []
        self.contents: list[tuple[str, str]] = []
        self.visuals: list[dict] = []

    def write_log(self, text: str) -> None:
        self.messages.append(str(text))
        try:
            self._log(str(text))
        except Exception:
            pass

    def show_content(self, title: str, text: str) -> None:
        self.contents.append((str(title), str(text)))

    def show_quiz(self, topic: str, questions, grade=None) -> None:
        self.write_log(f"Quiz ready: {topic} ({len(questions or [])} questions)")

    def show_review(self, title: str, summary: str, findings, unclear=None) -> None:
        self.contents.append((str(title), f"{summary}\n\n{len(findings or [])} finding(s)"))

    def show_video(self, source: str, title: str = "", muted: bool = True, audio_source: str = "") -> None:
        self.write_log(f"Video: {title or source}")

    def show_image(self, path: str, title: str = "") -> None:
        self.write_log(f"Image: {title or path}")

    def show_images(self, items, title: str = "", selected=None) -> None:
        self.images = list(items or [])
        self.selected_image = selected
        self.write_log(f"Images: {title or 'gallery'} ({len(self.images)} items)")

    def select_image(self, target) -> None:
        self.selected_image = target
        self.write_log(f"Image selected: {target}")

    def close_images(self) -> None:
        self.selected_image = None
        self.write_log("Images closed")

    def show_image_loading(self, title: str = "GENERATING IMAGE", prompt: str = "", stage: str = "Starting…") -> None:
        self.image_loading = {"title": title, "prompt": prompt, "stage": stage}
        self.write_log(f"{title}: {stage}")

    def hide_image_loading(self) -> None:
        self.image_loading = None

    def pilot_cursor(self, action: str, x: int = 0, y: int = 0, text: str = "") -> None:
        self.last_pilot_cursor = (action, int(x), int(y), str(text or ""))

    def show_visual(self, card: dict) -> None:
        self.visuals.append(dict(card or {}))

    def set_state(self, state: str) -> None:
        pass

    def notify(self, title: str, body: str = "") -> None:
        self.write_log(f"{title}: {body}" if body else title)
