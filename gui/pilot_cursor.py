"""gui/pilot_cursor.py — Glowing click-through Pilot Mode cursor overlay.

Draws JARVIS Pilot Mode's own animated pointer across ALL connected monitors
without ever blocking clicks or stealing focus:
  * Smooth eased glide to each target coordinate (virtual desktop coords)
  * Expanding ripple ring on click / double-click / right-click
  * Compact HUD pill label ("PILOT", "⌨ typing…", "PAUSED")
  * Zero CPU when hidden — animation timer runs only while visible

Must live on the Qt main thread (called via MainWindow._pilot_cursor_sig).
"""
from __future__ import annotations

import math
import time

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget

from gui.style import mono_font
from gui.theme import C


def _virtual_geometry() -> tuple[int, int, int, int]:
    try:
        from core import screen_verify
        vr = screen_verify.virtual_rect()
        w = int(vr.get("width", 0))
        h = int(vr.get("height", 0))
        if w > 0 and h > 0:
            return int(vr.get("left", 0)), int(vr.get("top", 0)), w, h
    except Exception:
        pass
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is not None and app.primaryScreen() is not None:
        g = app.primaryScreen().virtualGeometry()
        return g.x(), g.y(), g.width(), g.height()
    return 0, 0, 1920, 1080


class PilotCursorOverlay(QWidget):
    """Transparent always-on-top overlay displaying JARVIS Pilot's pointer."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        self._origin_x = 0
        self._origin_y = 0
        self._cur_x = 400.0
        self._cur_y = 300.0
        self._target_x = 400.0
        self._target_y = 300.0
        self._paused = False
        self._label = "PILOT"
        self._label_until = 0.0
        self._ripples: list[tuple[float, float, float, str]] = []  # (x, y, start_t, color_hex)
        self._phase = 0.0

        self._tmr = QTimer(self)
        self._tmr.setInterval(25)  # ~40 FPS while visible
        self._tmr.timeout.connect(self._tick)

    def _fit_virtual_desktop(self) -> None:
        lx, ty, w, h = _virtual_geometry()
        self._origin_x = lx
        self._origin_y = ty
        self.setGeometry(lx, ty, w, h)

    def handle_command(self, action: str, x: int = 0, y: int = 0, text: str = "") -> None:
        act = (action or "").strip().lower()
        now = time.monotonic()

        if act == "hide":
            self._tmr.stop()
            self._ripples.clear()
            self._paused = False
            self.hide()
            return

        if not self.isVisible():
            self._fit_virtual_desktop()
            if x or y:
                self._cur_x = float(x - self._origin_x)
                self._cur_y = float(y - self._origin_y)
                self._target_x = self._cur_x
                self._target_y = self._cur_y
            self.show()
            self.raise_()

        if not self._tmr.isActive():
            self._tmr.start()

        if act == "show":
            self._paused = False
            self._label = text or "PILOT"
            self._label_until = 0.0
            if x or y:
                self._target_x = float(x - self._origin_x)
                self._target_y = float(y - self._origin_y)
        elif act == "move":
            self._paused = False
            self._target_x = float(x - self._origin_x)
            self._target_y = float(y - self._origin_y)
            if text:
                self._label = text[:28]
                self._label_until = now + 2.5
            else:
                self._label = "PILOT"
                self._label_until = 0.0
        elif act == "click":
            self._paused = False
            tx = float(x - self._origin_x)
            ty = float(y - self._origin_y)
            self._target_x = tx
            self._target_y = ty
            self._cur_x = tx
            self._cur_y = ty
            col = C.AMB if "right" in (text or "").lower() else C.PRI
            self._ripples.append((tx, ty, now, col))
            if "double" in (text or "").lower():
                self._ripples.append((tx, ty, now + 0.12, col))
            self._label = text[:26] if text else "CLICK"
            self._label_until = now + 1.4
        elif act == "type":
            self._paused = False
            self._label = (text or "TYPING…")[:30]
            self._label_until = now + 2.0
        elif act == "pause":
            self._paused = True
            self._label = (text or "PAUSED")[:32]
            self._label_until = 0.0

        self.update()

    def _tick(self) -> None:
        now = time.monotonic()
        self._phase += 0.05

        # Smooth eased glide toward target
        dx = self._target_x - self._cur_x
        dy = self._target_y - self._cur_y
        if abs(dx) > 0.5 or abs(dy) > 0.5:
            self._cur_x += dx * 0.28
            self._cur_y += dy * 0.28
        else:
            self._cur_x = self._target_x
            self._cur_y = self._target_y

        # Drop expired click ripples
        self._ripples = [r for r in self._ripples if (now - r[2]) < 0.65]

        # Reset temporary badge text back to PILOT
        if not self._paused and self._label_until and now > self._label_until:
            self._label = "PILOT"
            self._label_until = 0.0

        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        now = time.monotonic()

        accent = QColor(C.AMB if self._paused else C.PRI)
        x, y = self._cur_x, self._cur_y

        # 1. Click ripple rings
        for rx, ry, t0, col_hex in self._ripples:
            age = now - t0
            if age < 0 or age >= 0.65:
                continue
            k = age / 0.65
            rad = 6.0 + k * 34.0
            rc = QColor(col_hex)
            rc.setAlpha(int((1.0 - k) * 210))
            p.setPen(QPen(rc, 2.2 * (1.0 - k * 0.4)))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(rx, ry), rad, rad)

        # 2. Subtle breathing halo around cursor tip
        pulse = 0.5 + 0.5 * math.sin(self._phase * 2.4)
        halo_c = QColor(accent)
        halo_c.setAlpha(int(55 + 45 * pulse))
        p.setPen(QPen(halo_c, 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(x, y), 9.0 + pulse * 3.5, 9.0 + pulse * 3.5)

        # 3. Crisp glowing pointer arrow
        arrow = QPolygonF([
            QPointF(x, y),
            QPointF(x, y + 22),
            QPointF(x + 6, y + 17),
            QPointF(x + 11, y + 26),
            QPointF(x + 14.5, y + 24),
            QPointF(x + 9.5, y + 15),
            QPointF(x + 16, y + 15),
        ])
        dark_outline = QColor("#00060a")
        dark_outline.setAlpha(210)
        p.setPen(QPen(dark_outline, 3.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(QColor(accent))
        p.drawPolygon(arrow)

        p.setPen(QPen(QColor(C.WHITE), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(QColor(accent))
        p.drawPolygon(arrow)

        # 4. Compact status pill next to pointer
        text = self._label or ("PAUSED" if self._paused else "PILOT")
        f = mono_font(7, QFont.Weight.Bold)
        p.setFont(f)
        fm = p.fontMetrics()
        tw = fm.horizontalAdvance(text)
        th = fm.height()
        pill = QRectF(x + 18, y + 16, tw + 12, th + 6)
        bg = QColor("#010d14")
        bg.setAlpha(220)
        p.setPen(QPen(accent, 1.2))
        p.setBrush(bg)
        path = QPainterPath()
        path.addRoundedRect(pill, 4.0, 4.0)
        p.drawPath(path)

        p.setPen(QColor(C.WHITE))
        p.drawText(pill, Qt.AlignmentFlag.AlignCenter, text)
