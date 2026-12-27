"""core/pilot_input_guard.py — Detect real user mouse or keyboard takeover.

Watches cursor position and keyboard state on a lightweight background thread
while Pilot Mode is active (pure ctypes on Windows — zero extra packages).

Pilot wraps its own moves/clicks/typing in `with guard.pilot_action():` so its
own injected input NEVER triggers a false takeover pause. The moment the USER
moves the mouse (> threshold px) or presses a key outside a Pilot action (or
presses Escape at ANY time), `on_takeover("mouse" | "keyboard")` fires once.
"""
from __future__ import annotations

import platform
import threading
import time
from contextlib import contextmanager
from typing import Callable, Iterator

_SYSTEM = platform.system()

# Common virtual-key codes monitored for user keyboard takeover (Windows).
_WATCH_VKS = (
    0x08,  # Backspace
    0x09,  # Tab
    0x0D,  # Enter
    0x1B,  # Escape (always stops even during Pilot action)
    0x20,  # Space
    0x25, 0x26, 0x27, 0x28,  # Arrows
    0x2E,  # Delete
    *range(0x30, 0x3A),  # 0-9
    *range(0x41, 0x5B),  # A-Z
)


def _get_cursor_pos() -> tuple[int, int] | None:
    if _SYSTEM != "Windows":
        return None
    try:
        import ctypes
        from ctypes import wintypes
        pt = wintypes.POINT()
        if ctypes.windll.user32.GetCursorPos(ctypes.byref(pt)):
            return int(pt.x), int(pt.y)
    except Exception:
        pass
    return None


def _any_key_down(escape_only: bool = False) -> int:
    """Return VK code of a newly pressed key, or 0."""
    if _SYSTEM != "Windows":
        return 0
    try:
        import ctypes
        u32 = ctypes.windll.user32
        if escape_only:
            return 0x1B if (u32.GetAsyncKeyState(0x1B) & 0x8000) else 0
        for vk in _WATCH_VKS:
            if u32.GetAsyncKeyState(vk) & 0x8000:
                return vk
    except Exception:
        pass
    return 0


class UserTakeoverGuard:
    """Monitors for real user mouse movement or key presses during Pilot Mode."""

    def __init__(
        self,
        on_takeover: Callable[[str], None],
        *,
        mouse_threshold_px: int = 24,
        grace_s: float = 0.28,
        poll_s: float = 0.04,
    ):
        self._on_takeover = on_takeover
        self._threshold = max(8, int(mouse_threshold_px))
        self._grace_s = max(0.05, float(grace_s))
        self._poll_s = max(0.02, float(poll_s))

        self._lock = threading.Lock()
        self._stop_ev = threading.Event()
        self._armed = True
        self._pilot_busy = 0
        self._pilot_until = 0.0
        self._ref_pos: tuple[int, int] | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self.rebaseline()
        self._stop_ev.clear()
        self._armed = True
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._watch, name="pilot-takeover-guard", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_ev.set()

    def rebaseline(self) -> None:
        """Reset reference cursor position and re-arm takeover detection."""
        pos = _get_cursor_pos()
        with self._lock:
            self._ref_pos = pos
            self._armed = True
            self._pilot_until = time.monotonic() + self._grace_s

    def disarm(self) -> None:
        with self._lock:
            self._armed = False

    @contextmanager
    def pilot_action(self) -> Iterator[None]:
        """Mark the block as Pilot's own mouse/keyboard action so it won't self-trigger."""
        with self._lock:
            self._pilot_busy += 1
        try:
            yield
        finally:
            pos = _get_cursor_pos()
            with self._lock:
                self._pilot_busy = max(0, self._pilot_busy - 1)
                self._pilot_until = time.monotonic() + self._grace_s
                if pos is not None:
                    self._ref_pos = pos

    def _check_once(self, pos: tuple[int, int] | None, key_vk: int, now: float) -> str:
        """Pure state-machine check (easy to unit test without hardware)."""
        with self._lock:
            if not self._armed:
                return ""
            in_pilot = self._pilot_busy > 0 or now < self._pilot_until
            if key_vk == 0x1B:
                self._armed = False
                return "keyboard"
            if in_pilot:
                if pos is not None:
                    self._ref_pos = pos
                return ""
            if key_vk:
                self._armed = False
                return "keyboard"
            if pos is not None:
                if self._ref_pos is None:
                    self._ref_pos = pos
                else:
                    dx = pos[0] - self._ref_pos[0]
                    dy = pos[1] - self._ref_pos[1]
                    if (dx * dx + dy * dy) >= (self._threshold * self._threshold):
                        self._armed = False
                        return "mouse"
            return ""

    def _watch(self) -> None:
        while not self._stop_ev.is_set():
            now = time.monotonic()
            with self._lock:
                in_pilot = self._pilot_busy > 0 or now < self._pilot_until
            pos = _get_cursor_pos()
            vk = _any_key_down(escape_only=in_pilot)
            source = self._check_once(pos, vk, now)
            if source:
                try:
                    self._on_takeover(source)
                except Exception:
                    pass
            time.sleep(self._poll_s)
