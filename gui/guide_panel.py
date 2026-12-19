"""gui/guide_panel.py — Torvis-style structured card User Guide overlay."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C
from memory.config_manager import get_assistant_name


def _card() -> QFrame:
    f = QFrame()
    f.setObjectName("HudCard")
    f.setStyleSheet(f"QFrame#HudCard {{ background: rgba(0, 18, 28, 175); border: 1px solid {C.BORDER}; border-radius: 4px; }}")
    return f


class GuidePanelOverlay(QWidget):
    _OW = 660

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"GuidePanelOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        name = get_assistant_name() or "JARVIS"

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        hrow = QHBoxLayout()
        hdr = QLabel("USER GUIDE")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        hrow.addWidget(hdr)
        hrow.addStretch()
        slogan = QLabel(f"You think it. {name} does it.")
        slogan.setFont(px_font(10))
        slogan.setStyleSheet(f"color: {C.PRI_DIM}; background: transparent;")
        hrow.addWidget(slogan)
        root.addLayout(hrow)

        sections = [
            (f"WHAT {name.upper()} IS FOR", [
                ("Core", f"{name} is an assistant you talk to that controls your computer (apps, windows, settings, files), sees your screen when you ask, and keeps working from your phone when you are away."),
                ("How it works", f"You decide what needs doing; {name} takes care of the steps and asks before anything risky."),
            ]),
            (f"TALKING TO {name.upper()}", [
                ("Voice", f'Say "Hey {name}" (or press your Push-to-Talk key), then speak normally.'),
                ("Type & drop files", "Write in the command box at the bottom right. Drop a PDF, image, or doc there to ask about it."),
                ("Stop / Mute", "Escape or Interrupt stops it mid-sentence; F4 mutes the microphone; F11 toggles fullscreen."),
            ]),
            ("THE SETUP MENU (⚙)", [
                ("Phone", "Link your phone via JARVIS Phone App (E2EE QR code) or a private Telegram bot."),
                ("Phone Control", "Choose exactly what your phone may do: run requests, screenshots, camera, files, confirm taps, and 90-day audit log."),
                ("Remote Mode", "Keep this PC awake, turn the screen off, inspect Wake-on-LAN / smart plugs, and run sleep/wake checks."),
                ("Connected Apps", "Search the live MCP registry (Canva, Notion, GitHub, Figma, Linear, etc.) and let JARVIS work in them."),
                ("Plugins & Settings", "Enable extra skills and configure every plugin inside searchable collapsible cards."),
            ]),
            ("FROM YOUR PHONE", [
                ("Commands", "With Phone Control ON: /sys checks status, /screen sends a screenshot, /cam snaps webcam, /sleep or /shutdown asks for confirmation, and /stop shuts phone control OFF immediately."),
                ("Safety", "Every step requested from the phone passes the safety judge, asks for confirmation with buttons, and logs only tool/outcome metadata — never message content."),
            ]),
            ("SAFETY & PRIVACY", [
                ("Ask first", "Anything that deletes, sends, pays, or switches off asks you first on screen or on your phone."),
                ("Trash & undo", "Deleted files go to the Recycle Bin, and many steps can be undone by saying 'undo'."),
            ]),
        ]

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 14, 0)
        bl.setSpacing(8)

        for title, rows in sections:
            c = _card()
            cl = QVBoxLayout(c)
            cl.setContentsMargins(14, 11, 14, 11)
            cl.setSpacing(6)
            tl = QLabel(title)
            tl.setFont(hud_font(9, QFont.Weight.Bold))
            tl.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
            cl.addWidget(tl)
            for k, v in rows:
                rl = QHBoxLayout()
                rl.setSpacing(10)
                kl = QLabel(k.upper())
                kl.setFixedWidth(120)
                kl.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                kl.setFont(hud_font(8, QFont.Weight.Bold))
                kl.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none; padding-top: 2px;")
                vl = QLabel(v)
                vl.setWordWrap(True)
                vl.setFont(px_font(10))
                vl.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
                rl.addWidget(kl)
                rl.addWidget(vl, 1)
                cl.addLayout(rl)
            bl.addWidget(c)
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
        self.resize(self._OW, 610)
