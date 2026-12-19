"""gui/cloud_panel.py — Torvis-style Cloud Body & Cloud Memory card panel."""
from __future__ import annotations

import os
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
    QVBoxLayout, QWidget,
)

from core import cloudmemory
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C
from memory.config_manager import get_plugin_setting, save_plugin_config

_INPUT_CSS = (
    f"QLineEdit {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; "
    f"border-radius: 3px; padding: 6px 10px; }}"
    f"QLineEdit:focus {{ border-color: {C.PRI}; }}"
)


def _card(bg: str = "rgba(0, 18, 28, 175)", border: str | None = None) -> QFrame:
    f = QFrame()
    f.setObjectName("HudCard")
    f.setStyleSheet(f"QFrame#HudCard {{ background: {bg}; border: 1px solid {border or C.BORDER}; border-radius: 4px; }}")
    return f


class CloudPanelOverlay(QWidget):
    _OW = 600

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"CloudPanelOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        self._last_export_dir = ""
        self._confirm_clear = False

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        code_now = str(get_plugin_setting("cloud_agent", "pair_code", "") or "")
        hdr_row = QHBoxLayout()
        hdr = QLabel("CLOUD BODY & MEMORY")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        hdr_row.addWidget(hdr)
        hdr_row.addStretch()
        self._pill = QLabel("PAIRED" if code_now else "LOCAL ONLY")
        pcol = C.GREEN if code_now else C.TEXT_DIM
        self._pill.setFont(hud_font(8, QFont.Weight.Bold))
        self._pill.setStyleSheet(
            f"color: {pcol}; background: transparent; border: 1px solid {pcol}; "
            f"border-radius: 3px; padding: 2px 8px;"
        )
        hdr_row.addWidget(self._pill)
        root.addLayout(hdr_row)

        why = QLabel(
            "Your self-hosted cloud body lets JARVIS answer on your phone while this "
            "computer is off — with your same memory, reminders, and encrypted relay."
        )
        why.setWordWrap(True)
        why.setFont(px_font(11))
        why.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(why)

        self._msg = QLabel("")
        self._msg.setWordWrap(True)
        self._msg.setFont(px_font(10))
        self._msg.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._msg.hide()
        root.addWidget(self._msg)

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 14, 0)
        bl.setSpacing(8)

        # Card 1: Self-hosted VPS pairing
        c1 = _card()
        l1 = QVBoxLayout(c1)
        l1.setContentsMargins(14, 12, 14, 12)
        l1.setSpacing(6)
        t1 = QLabel("1. SELF-HOSTED SERVER PAIRING (core/cloud.py)")
        t1.setFont(hud_font(9, QFont.Weight.Bold))
        t1.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        l1.addWidget(t1)
        n1 = QLabel(
            "Run `python -m core.cloud` on your own VPS, then paste its pairing code below. "
            "Leave blank if you only use JARVIS on this computer or over local LAN."
        )
        n1.setWordWrap(True)
        n1.setFont(px_font(9))
        n1.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        l1.addWidget(n1)

        crow = QHBoxLayout()
        self._code = QLineEdit(code_now)
        self._code.setEchoMode(QLineEdit.EchoMode.Password)
        self._code.setPlaceholderText("Paste pairing code from core.cloud")
        self._code.setFixedHeight(32)
        self._code.setStyleSheet(_INPUT_CSS)
        crow.addWidget(self._code, 1)
        eye = QPushButton("SHOW")
        eye.setFixedSize(56, 32)
        eye.setCheckable(True)
        eye.setStyleSheet(btn_css("dim"))
        eye.toggled.connect(lambda on: (
            self._code.setEchoMode(QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password),
            eye.setText("HIDE" if on else "SHOW"),
        ))
        crow.addWidget(eye)
        l1.addLayout(crow)

        brow = QHBoxLayout()
        save_b = QPushButton("SAVE PAIRING CODE")
        save_b.setFixedHeight(30)
        save_b.setStyleSheet(btn_css("primary"))
        save_b.clicked.connect(self._save)
        brow.addWidget(save_b)
        clear_b = QPushButton("CLEAR CODE")
        clear_b.setFixedHeight(30)
        clear_b.setStyleSheet(btn_css("dim"))
        clear_b.clicked.connect(self._clear_code)
        brow.addWidget(clear_b)
        l1.addLayout(brow)
        bl.addWidget(c1)

        # Card 2: Download / export memory
        c2 = _card()
        l2 = QVBoxLayout(c2)
        l2.setContentsMargins(14, 12, 14, 12)
        l2.setSpacing(6)
        t2 = QLabel("2. YOUR DATA & BACKUP")
        t2.setFont(hud_font(9, QFont.Weight.Bold))
        t2.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        l2.addWidget(t2)
        n2 = QLabel(
            "Download a JSON backup of your non-secret memory (long-term facts, routines, "
            "and action journal) to keep or move to another computer."
        )
        n2.setWordWrap(True)
        n2.setFont(px_font(9))
        n2.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        l2.addWidget(n2)

        erow = QHBoxLayout()
        exp_b = QPushButton("DOWNLOAD MY DATA")
        exp_b.setFixedHeight(30)
        exp_b.setStyleSheet(btn_css("primary"))
        exp_b.clicked.connect(self._export)
        erow.addWidget(exp_b)
        self._open_dir_b = QPushButton("OPEN FOLDER")
        self._open_dir_b.setFixedHeight(30)
        self._open_dir_b.setStyleSheet(btn_css("dim"))
        self._open_dir_b.clicked.connect(self._open_export_folder)
        self._open_dir_b.hide()
        erow.addWidget(self._open_dir_b)
        l2.addLayout(erow)
        bl.addWidget(c2)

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
        self.resize(self._OW, 460)

    def _show_msg(self, text: str, col: str | None = None) -> None:
        self._msg.setText(text)
        self._msg.setStyleSheet(f"color: {col or C.ACC2}; background: transparent;")
        self._msg.show()

    def _save(self) -> None:
        code = self._code.text().strip()
        save_plugin_config("cloud_agent", {"pair_code": code})
        pcol = C.GREEN if code else C.TEXT_DIM
        self._pill.setText("PAIRED" if code else "LOCAL ONLY")
        self._pill.setStyleSheet(
            f"color: {pcol}; background: transparent; border: 1px solid {pcol}; "
            f"border-radius: 3px; padding: 2px 8px;"
        )
        self._show_msg("Pairing code saved. Enable Cloud Agent in Plugins to connect.", C.GREEN)

    def _clear_code(self) -> None:
        if not self._confirm_clear:
            self._confirm_clear = True
            self._show_msg("Click CLEAR CODE again to remove the saved VPS pairing code.", C.ACC2)
            return
        self._confirm_clear = False
        self._code.clear()
        self._save()

    def _export(self) -> None:
        res = cloudmemory.export_bundle()
        self._last_export_dir = str(Path(res["path"]).parent)
        self._open_dir_b.show()
        self._show_msg(f"Saved: {res['path']} ({res['size']} bytes).", C.GREEN)

    def _open_export_folder(self) -> None:
        if self._last_export_dir and hasattr(os, "startfile"):
            try:
                os.startfile(self._last_export_dir)
            except OSError:
                pass
