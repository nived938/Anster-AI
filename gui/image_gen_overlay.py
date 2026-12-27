"""gui/image_gen_overlay.py — Animated HUD placeholder while AI images generate.

Displays a ChatGPT/Gemini-style shimmering generation canvas inside the main
JARVIS HUD centre stack while `ai_photo_studio` creates or edits an image:
  * Diagonal shimmering gradient sweep across a rounded frame
  * Rotating arc-reactor scanner ring + corner reticle brackets
  * Live horizontal scanline sweep + pulsing horizon icon
  * Prompt text, live stage label ("Rendering on Cloudflare FLUX.2 (30 steps)…")
  * Live elapsed timer + sliding indeterminate progress bar

Timer runs ONLY while active (zero CPU overhead when hidden). Uses `gui.theme.C`
and `gui.style` fonts so live re-theming works automatically.
"""
from __future__ import annotations

import math
import time

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from gui.style import hud_font, mono_font
from gui.theme import C


class _ShimmerCanvas(QWidget):
    """Custom-painted shimmering preview box with rotating HUD scanner."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._phase = 0.0
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(240, 200)

    def advance(self, dt: float) -> None:
        self._phase += dt
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w, h = float(self.width()), float(self.height())
        if w < 20 or h < 20:
            return

        # Keep a tasteful square-ish preview card centered inside the view
        side = max(160.0, min(w - 28.0, h - 18.0, 440.0))
        cw = min(w - 24.0, side * 1.12)
        ch = min(h - 14.0, side)
        cx = (w - cw) / 2.0
        cy = (h - ch) / 2.0
        rect = QRectF(cx, cy, cw, ch)

        pri = QColor(C.PRI)
        amb = QColor(C.AMB)
        panel = QColor(C.PANEL2)
        border = QColor(C.BORDER_B)

        # Clipped rounded preview surface
        clip = QPainterPath()
        clip.addRoundedRect(rect, 10.0, 10.0)
        p.save()
        p.setClipPath(clip)

        p.fillRect(rect, panel)

        # Soft breathing radial aura
        pulse = 0.5 + 0.5 * math.sin(self._phase * 2.2)
        center = rect.center()
        rad = QRadialGradient(center, max(cw, ch) * 0.62)
        c1 = QColor(pri)
        c1.setAlpha(int(48 + 38 * pulse))
        c2 = QColor(amb)
        c2.setAlpha(int(14 + 16 * (1.0 - pulse)))
        c3 = QColor(panel)
        c3.setAlpha(0)
        rad.setColorAt(0.0, c1)
        rad.setColorAt(0.5, c2)
        rad.setColorAt(1.0, c3)
        p.fillRect(rect, rad)

        # Subtle dot/grid matrix (very faint)
        grid_col = QColor(pri)
        grid_col.setAlpha(18)
        p.setPen(QPen(grid_col, 1.0))
        step = 28.0
        x = cx + step
        while x < cx + cw:
            p.drawLine(QPointF(x, cy), QPointF(x, cy + ch))
            x += step
        y = cy + step
        while y < cy + ch:
            p.drawLine(QPointF(cx, y), QPointF(cx + cw, y))
            y += step

        # Diagonal shimmer sweep (ChatGPT/Gemini style)
        t_sweep = (self._phase * 0.55) % 1.4 - 0.2
        sx0 = cx + cw * (t_sweep - 0.35)
        sx1 = cx + cw * (t_sweep + 0.35)
        shim = QLinearGradient(sx0, cy, sx1, cy + ch)
        t0 = QColor(pri); t0.setAlpha(0)
        t1 = QColor(pri); t1.setAlpha(46)
        t2 = QColor(C.WHITE); t2.setAlpha(30)
        shim.setColorAt(0.0, t0)
        shim.setColorAt(0.45, t1)
        shim.setColorAt(0.52, t2)
        shim.setColorAt(1.0, t0)
        p.fillRect(rect, shim)

        # Horizontal scanline gliding top -> bottom
        scan_y = cy + ((self._phase * 0.42) % 1.0) * ch
        scan_pen = QPen(QColor(pri.red(), pri.green(), pri.blue(), 110), 1.5)
        p.setPen(scan_pen)
        p.drawLine(QPointF(cx, scan_y), QPointF(cx + cw, scan_y))

        # Rotating broken arc scanner around center
        r_outer = min(cw, ch) * 0.23
        arc_rect = QRectF(center.x() - r_outer, center.y() - r_outer, r_outer * 2, r_outer * 2)
        rot_deg = (self._phase * 110.0) % 360.0
        arc_pen = QPen(pri, 2.2)
        arc_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(arc_pen)
        p.drawArc(arc_rect, int(rot_deg * 16), int(95 * 16))
        p.drawArc(arc_rect, int((rot_deg + 180) * 16), int(70 * 16))

        r_inner = r_outer * 0.72
        inner_rect = QRectF(center.x() - r_inner, center.y() - r_inner, r_inner * 2, r_inner * 2)
        arc2 = QPen(amb, 1.6)
        arc2.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(arc2)
        p.drawArc(inner_rect, int(-rot_deg * 1.6 * 16), int(120 * 16))

        # Minimal image glyph inside the ring
        s = r_inner * 0.48
        ic_rect = QRectF(center.x() - s, center.y() - s * 0.78, s * 2, s * 1.56)
        ic_col = QColor(C.WHITE)
        ic_col.setAlpha(int(145 + 85 * pulse))
        p.setPen(QPen(ic_col, 1.6))
        p.drawRoundedRect(ic_rect, 3.0, 3.0)
        # Mountain line
        p.drawPolyline([
            QPointF(ic_rect.left() + s * 0.25, ic_rect.bottom() - s * 0.26),
            QPointF(ic_rect.left() + s * 0.75, ic_rect.center().y() + s * 0.05),
            QPointF(ic_rect.left() + s * 1.15, ic_rect.bottom() - s * 0.34),
            QPointF(ic_rect.right() - s * 0.24, ic_rect.bottom() - s * 0.26),
        ])
        # Sun dot
        sun_c = QPointF(ic_rect.right() - s * 0.52, ic_rect.top() + s * 0.42)
        p.setBrush(ic_col)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(sun_c, max(2.2, s * 0.14), max(2.2, s * 0.14))
        p.setBrush(Qt.BrushStyle.NoBrush)

        # Bottom indeterminate progress sweep bar inside the preview frame
        bar_h = 3.0
        bar_y = rect.bottom() - bar_h - 0.5
        bar_bg = QColor(C.BORDER)
        bar_bg.setAlpha(160)
        p.fillRect(QRectF(cx, bar_y, cw, bar_h), bar_bg)
        seg_w = cw * 0.30
        seg_x = cx + (((self._phase * 0.85) % 1.35) - 0.30) * cw
        seg_grad = QLinearGradient(seg_x, bar_y, seg_x + seg_w, bar_y)
        seg_grad.setColorAt(0.0, t0)
        seg_grad.setColorAt(0.5, pri)
        seg_grad.setColorAt(1.0, t0)
        p.fillRect(QRectF(max(cx, seg_x), bar_y, max(0.0, min(cx + cw, seg_x + seg_w) - max(cx, seg_x)), bar_h), seg_grad)

        p.restore()

        # Frame border + crisp corner brackets
        border.setAlpha(180)
        p.setPen(QPen(border, 1.0))
        p.drawRoundedRect(rect, 10.0, 10.0)

        p.setPen(QPen(pri, 2.0))
        bl = 14.0
        for px, py, dx, dy in (
            (rect.left(), rect.top(), 1, 1),
            (rect.right(), rect.top(), -1, 1),
            (rect.left(), rect.bottom(), 1, -1),
            (rect.right(), rect.bottom(), -1, -1),
        ):
            p.drawLine(QPointF(px, py), QPointF(px + dx * bl, py))
            p.drawLine(QPointF(px, py), QPointF(px, py + dy * bl))


class ImageGenOverlay(QWidget):
    """Main HUD page shown while JARVIS generates or edits an AI image."""

    close_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._start_t = 0.0
        self._active = False
        self.setStyleSheet(f"background: {C.BG};")

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 14, 10, 10)
        root.setSpacing(8)

        # Framed 30px header bar (matches _video_hdr_bar — never clips)
        hdr_bar = QFrame()
        hdr_bar.setFixedHeight(30)
        hdr_bar.setStyleSheet(
            f"QFrame {{ background: {C.PANEL2}; border: 1px solid {C.BORDER}; border-radius: 3px; }}"
        )
        hdr = QHBoxLayout(hdr_bar)
        hdr.setContentsMargins(10, 0, 6, 0)
        hdr.setSpacing(6)

        self._title_lbl = QLabel("◈  GENERATING IMAGE")
        self._title_lbl.setFont(hud_font(9, QFont.Weight.Bold))
        self._title_lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self._title_lbl.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        hdr.addWidget(self._title_lbl, stretch=1)

        self._timer_lbl = QLabel("00:00.0")
        self._timer_lbl.setFont(mono_font(8, QFont.Weight.Bold))
        self._timer_lbl.setStyleSheet(f"color: {C.AMB}; background: transparent; border: none;")
        hdr.addWidget(self._timer_lbl)

        hide_btn = QPushButton("✕  HIDE")
        hide_btn.setFont(hud_font(8, QFont.Weight.Bold))
        hide_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        hide_btn.setStyleSheet(f"""
            QPushButton {{
                color: {C.TEXT_DIM}; background: transparent;
                border: none; padding: 2px 6px;
            }}
            QPushButton:hover {{ color: {C.PRI}; }}
        """)
        hide_btn.clicked.connect(self.close_requested.emit)
        hdr.addWidget(hide_btn)
        root.addWidget(hdr_bar)

        # Animated shimmering preview canvas
        self._canvas = _ShimmerCanvas(self)
        root.addWidget(self._canvas, stretch=1)

        # Live prompt + stage readout card
        info = QFrame()
        info.setObjectName("GenInfo")
        info.setStyleSheet(
            f"QFrame#GenInfo {{ background: {C.PANEL2}; border: 1px solid {C.BORDER}; border-radius: 4px; }}"
        )
        il = QVBoxLayout(info)
        il.setContentsMargins(12, 8, 12, 8)
        il.setSpacing(3)

        self._stage_lbl = QLabel("Preparing image pipeline…")
        self._stage_lbl.setFont(hud_font(9, QFont.Weight.Bold))
        self._stage_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._stage_lbl.setStyleSheet(f"color: {C.WHITE}; background: transparent; border: none;")
        il.addWidget(self._stage_lbl)

        self._prompt_lbl = QLabel("")
        self._prompt_lbl.setFont(mono_font(8))
        self._prompt_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._prompt_lbl.setWordWrap(True)
        self._prompt_lbl.setStyleSheet(f"color: {C.TEXT_MED}; background: transparent; border: none;")
        il.addWidget(self._prompt_lbl)
        root.addWidget(info)

        # 30 FPS animation timer — runs ONLY while generating
        self._tmr = QTimer(self)
        self._tmr.setInterval(33)
        self._tmr.timeout.connect(self._tick)

    def start_loading(self, title: str = "GENERATING IMAGE", prompt: str = "", stage: str = "Starting…") -> None:
        t = (title or "GENERATING IMAGE").strip().upper()[:42]
        self._title_lbl.setText(f"◈  {t}")
        self._prompt_lbl.setText((prompt or "").strip()[:180])
        self._prompt_lbl.setVisible(bool((prompt or "").strip()))
        self._stage_lbl.setText((stage or "Generating…").strip()[:100])
        if not self._active:
            self._start_t = time.monotonic()
            self._active = True
            self._timer_lbl.setText("00:00.0")
        if not self._tmr.isActive():
            self._tmr.start()

    def stop_loading(self) -> None:
        self._active = False
        if self._tmr.isActive():
            self._tmr.stop()

    def state(self) -> dict:
        return {
            "active": self._active,
            "stage": self._stage_lbl.text(),
            "prompt": self._prompt_lbl.text(),
            "elapsed": round(time.monotonic() - self._start_t, 1) if self._active else 0.0,
        }

    def _tick(self) -> None:
        self._canvas.advance(0.033)
        if self._active:
            el = max(0.0, time.monotonic() - self._start_t)
            mins = int(el) // 60
            secs = el - mins * 60
            self._timer_lbl.setText(f"{mins:02d}:{secs:04.1f}")
