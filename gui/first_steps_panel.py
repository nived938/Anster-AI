"""gui/first_steps_panel.py — Torvis-style interactive First Steps cards with
try-it chips, progress bar, and featured Connect-Your-Phone card.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QScrollArea,
    QVBoxLayout, QWidget,
)

from core import first_steps, phone
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C
from memory.config_manager import get_assistant_name


def _card(bg: str = "rgba(0, 18, 28, 175)", border: str | None = None) -> QFrame:
    f = QFrame()
    f.setObjectName("HudCard")
    f.setStyleSheet(f"QFrame#HudCard {{ background: {bg}; border: 1px solid {border or C.BORDER}; border-radius: 4px; }}")
    return f


class FirstStepsOverlay(QWidget):
    say_requested = pyqtSignal(str)
    _OW = 600

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"FirstStepsOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        name = get_assistant_name() or "JARVIS"
        done_n, total_n = first_steps.progress()

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        hrow = QHBoxLayout()
        hdr = QLabel("FIRST STEPS")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        hrow.addWidget(hdr)
        hrow.addStretch()
        cnt = QLabel(f"{done_n}/{total_n}")
        cnt.setFont(hud_font(9, QFont.Weight.Bold))
        cnt.setStyleSheet(
            f"color: {C.GREEN if done_n == total_n else C.PRI}; "
            f"background: rgba(0, 26, 38, 180); border: 1px solid {C.BORDER_B}; "
            f"border-radius: 3px; padding: 2px 9px;"
        )
        hrow.addWidget(cnt)
        root.addLayout(hrow)

        intro = QLabel(
            f"{name} does three things for you. Try one of each: say it out loud, or click a chip."
        )
        intro.setWordWrap(True)
        intro.setFont(px_font(11))
        intro.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(intro)

        bar = QProgressBar()
        bar.setRange(0, max(1, total_n))
        bar.setValue(done_n)
        bar.setTextVisible(False)
        bar.setFixedHeight(6)
        bar.setStyleSheet(
            f"QProgressBar {{ background: #000d12; border: 1px solid {C.BORDER}; border-radius: 3px; }}"
            f"QProgressBar::chunk {{ background: {C.GREEN if done_n == total_n else C.PRI}; border-radius: 2px; }}"
        )
        root.addWidget(bar)

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 14, 0)
        bl.setSpacing(8)

        for it in first_steps.items():
            done = bool(it.get("done"))
            c = _card("rgba(0, 32, 22, 165)" if done else "rgba(0, 18, 28, 175)",
                      C.GREEN if done else C.BORDER)
            cl = QVBoxLayout(c)
            cl.setContentsMargins(14, 10, 14, 10)
            cl.setSpacing(6)

            top = QHBoxLayout()
            mark = QLabel("✓" if done else "○")
            mark.setFont(hud_font(11, QFont.Weight.Bold))
            mark.setStyleSheet(f"color: {C.GREEN if done else C.PRI_DIM}; background: transparent; border: none;")
            top.addWidget(mark)
            title = QLabel(str(it.get("title") or ""))
            title.setFont(hud_font(10, QFont.Weight.Bold))
            title.setStyleSheet(f"color: {C.GREEN if done else C.TEXT}; background: transparent; border: none;")
            top.addWidget(title, 1)
            if done:
                dl = QLabel("DONE")
                dl.setFont(hud_font(7, QFont.Weight.Bold))
                dl.setStyleSheet(f"color: {C.GREEN}; background: transparent; border: none;")
                top.addWidget(dl)
            cl.addLayout(top)

            say_txt = str(it.get("say") or "")
            if say_txt:
                chip = QPushButton(f"“{say_txt}”")
                chip.setToolTip("Click to say it")
                chip.setCursor(Qt.CursorShape.PointingHandCursor)
                chip.setFont(px_font(10))
                chip.setStyleSheet(
                    f"QPushButton {{ background: rgba(0, 32, 46, 170); color: {C.PRI}; "
                    f"border: 1px solid {C.PRI_DIM}; border-radius: 3px; text-align: left; padding: 6px 10px; }}"
                    f"QPushButton:hover {{ background: {C.PRI_GHO}; border-color: {C.PRI}; }}"
                )
                chip.clicked.connect(lambda _c=False, s=say_txt: self.say_requested.emit(s))
                cl.addWidget(chip)
            bl.addWidget(c)

        # Featured Connect Your Phone card
        if not phone.linked():
            pc = _card("rgba(0, 26, 40, 195)", C.PRI_DIM)
            pl = QHBoxLayout(pc)
            pl.setContentsMargins(14, 12, 14, 12)
            vl = QVBoxLayout()
            pt = QLabel("CONNECT YOUR PHONE")
            pt.setFont(hud_font(9, QFont.Weight.Bold))
            pt.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
            vl.addWidget(pt)
            pd = QLabel("Talk to JARVIS from your phone and get its answers there, wherever you are.")
            pd.setWordWrap(True)
            pd.setFont(px_font(9))
            pd.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
            vl.addWidget(pd)
            pl.addLayout(vl, 1)
            pb = QPushButton("CONNECT NOW")
            pb.setFixedSize(112, 30)
            pb.setStyleSheet(btn_css("primary"))
            pb.clicked.connect(self._open_phone)
            pl.addWidget(pb)
            bl.addWidget(pc)

        hint = QLabel("Each job has more skills in Plugin Manager, and this panel reopens from Setup.")
        hint.setWordWrap(True)
        hint.setFont(px_font(9))
        hint.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        bl.addWidget(hint)
        bl.addStretch()

        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sc.setStyleSheet("QScrollArea { background: transparent; border: none; }" + scroll_css())
        sc.viewport().setStyleSheet("background: transparent;")
        root.addWidget(sc, 1)

        close_b = QPushButton("CLOSE")
        close_b.setFixedHeight(32)
        close_b.setStyleSheet(btn_css("dim"))
        close_b.clicked.connect(self.hide)
        root.addWidget(close_b)
        self.resize(self._OW, 580)

    def _open_phone(self) -> None:
        par = self.parentWidget()
        win = par.window() if par is not None else None
        opener = getattr(win, "_open_named_panel", None)
        if callable(opener):
            self.hide()
            opener("phone")
