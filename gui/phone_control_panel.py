"""gui/phone_control_panel.py — Torvis-style Phone Control permission cards,
1x/2x/3x risk confirmation picker, kill switch, and expandable 90-day audit log.
"""
from __future__ import annotations

import time
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QButtonGroup, QCheckBox, QFrame, QHBoxLayout, QLabel, QPushButton,
    QRadioButton, QScrollArea, QVBoxLayout, QWidget,
)

from core import phone, remotelog, remotemode
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C


def _card(bg: str = "rgba(0, 18, 28, 175)", border: str | None = None) -> QFrame:
    f = QFrame()
    f.setObjectName("HudCard")
    f.setStyleSheet(f"QFrame#HudCard {{ background: {bg}; border: 1px solid {border or C.BORDER}; border-radius: 4px; }}")
    return f


class PhoneControlOverlay(QWidget):
    _OW = 640

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"PhoneControlOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        cfg = remotemode.settings()
        self._checks: dict[str, QCheckBox] = {}
        self._log_open = False

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        hdr = QLabel("PHONE CONTROL")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        root.addWidget(hdr)

        why = QLabel(
            "Choose what your phone may do on this computer. A change applies to the next "
            "message from the phone."
        )
        why.setWordWrap(True)
        why.setFont(px_font(11))
        why.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(why)

        self._notice = QLabel("")
        self._notice.setWordWrap(True)
        self._notice.setFont(px_font(10))
        self._notice.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._notice.hide()
        root.addWidget(self._notice)

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 14, 0)
        bl.setSpacing(8)

        # Banner when no phone is connected
        if not phone.linked():
            nb = _card("rgba(90, 55, 0, 90)", C.ACC2)
            nl = QHBoxLayout(nb)
            nl.setContentsMargins(12, 10, 12, 10)
            nt = QLabel("No phone is connected yet. Connect one first; then choose here what it may do.")
            nt.setWordWrap(True)
            nt.setFont(px_font(10))
            nt.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
            nl.addWidget(nt, 1)
            cb = QPushButton("CONNECT PHONE")
            cb.setFixedSize(144, 28)
            cb.setStyleSheet(btn_css("primary") + "QPushButton { padding: 0 6px; }")
            cb.clicked.connect(lambda: self._open_wizard())
            nl.addWidget(cb)
            bl.addWidget(nb)

        downloads = str(Path.home() / "Downloads" / "JARVIS")
        perms = [
            ("master", "Let my phone control this computer",
             "Off: nothing from the phone reaches this computer — no request, file or picture. "
             "Your assistant still answers on the phone."),
            ("accept_commands", "Requests from the phone run on this computer",
             "What you write or say to your phone is done here: open apps, find files, work through programs…"),
            ("allow_screen", "Screen and webcam pictures to the phone",
             "The phone may be sent what is on this screen, or a webcam picture, when you ask for it."),
            ("files_in", "Files from the phone to this computer",
             f"Files you send from your phone are saved in: {downloads}"),
            ("files_out", "Files from this computer to the phone",
             'When you ask ("send me the report on my desktop"), the file is sent to your phone.'),
            ("speak_phone_answers", "Also speak answers to the phone out loud on this computer",
             "Off: an answer to your phone is heard on the phone only, and shown here as text."),
        ]

        for key, title, note in perms:
            card = _card("rgba(0, 26, 38, 175)" if key == "master" else "rgba(0, 16, 26, 175)",
                         C.PRI_DIM if key == "master" else C.BORDER)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(12, 9, 12, 9)
            cl.setSpacing(3)
            chk = QCheckBox(title)
            chk.setFont(hud_font(9, QFont.Weight.Bold if key == "master" else QFont.Weight.Normal))
            chk.setStyleSheet(f"QCheckBox {{ color: {C.TEXT}; background: transparent; border: none; spacing: 8px; }}")
            chk.setChecked(bool(cfg.get(key, False)))
            chk.toggled.connect(lambda val, k=key: self._on_toggle(k, val))
            cl.addWidget(chk)
            nl = QLabel(note)
            nl.setWordWrap(True)
            nl.setFont(px_font(9))
            nl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none; padding-left: 24px;")
            cl.addWidget(nl)
            self._checks[key] = chk
            bl.addWidget(card)

        # Confirmation card
        conf_card = _card()
        cfl = QVBoxLayout(conf_card)
        cfl.setContentsMargins(12, 10, 12, 10)
        cfl.setSpacing(6)
        ct = QLabel("CONFIRMING RISKY STEPS ON THE PHONE")
        ct.setFont(hud_font(9, QFont.Weight.Bold))
        ct.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        cfl.addWidget(ct)
        cn = QLabel(
            "Every step asked for from the phone is checked first. Ordinary ones run at once; "
            "shutting down, deleting files, sending messages, or running commands ask on your phone first."
        )
        cn.setWordWrap(True)
        cn.setFont(px_font(9))
        cn.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        cfl.addWidget(cn)

        rb_css = f"QRadioButton {{ color: {C.TEXT}; background: transparent; border: none; spacing: 6px; }}"
        srow = QHBoxLayout()
        sg = QButtonGroup(self)
        rb_imp = QRadioButton("Important steps (recommended)")
        rb_all = QRadioButton("Every step")
        for rb, val in ((rb_imp, "important"), (rb_all, "every")):
            rb.setFont(px_font(10))
            rb.setStyleSheet(rb_css)
            rb.setChecked(str(cfg.get("confirm_scope", "important")) == val)
            rb.toggled.connect(lambda on, v=val: on and remotemode.set_phone_control(confirm_scope=v))
            sg.addButton(rb)
            srow.addWidget(rb)
        srow.addStretch()
        cfl.addLayout(srow)

        crow = QHBoxLayout()
        tl = QLabel("Confirm taps:")
        tl.setFont(px_font(10))
        tl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        crow.addWidget(tl)
        cg = QButtonGroup(self)
        cur_n = int(cfg.get("confirm_count", 2) or 2)
        for n in (1, 2, 3):
            lbl = f"{n}×" + (" (recommended)" if n == 2 else "")
            rb = QRadioButton(lbl)
            rb.setFont(px_font(10))
            rb.setStyleSheet(rb_css)
            rb.setChecked(cur_n == n)
            rb.toggled.connect(lambda on, v=n: on and remotemode.set_phone_control(confirm_count=v))
            cg.addButton(rb)
            crow.addWidget(rb)
        crow.addStretch()
        cfl.addLayout(crow)
        bl.addWidget(conf_card)

        # Emergency kill switch
        stop_btn = QPushButton("STOP EVERYTHING NOW")
        stop_btn.setFixedHeight(34)
        stop_btn.setFont(hud_font(9, QFont.Weight.Bold))
        stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        stop_btn.setStyleSheet(
            "QPushButton { background: rgba(180,30,30,0.28); color: #ff8080; "
            "border: 1px solid #ff5555; border-radius: 3px; }"
            "QPushButton:hover { background: rgba(200,40,40,0.45); }"
        )
        stop_btn.clicked.connect(self._stop_all)
        bl.addWidget(stop_btn)

        # Expandable recent steps audit log
        self._log_toggle = QPushButton("▸  Recent steps from the phone  (Show)")
        self._log_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._log_toggle.setFont(px_font(10))
        self._log_toggle.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {C.PRI_DIM}; border: none; text-align: left; padding: 4px 0; }}"
            f"QPushButton:hover {{ color: {C.PRI}; }}"
        )
        self._log_toggle.clicked.connect(self._toggle_log)
        bl.addWidget(self._log_toggle)

        self._log_card = _card("rgba(0, 10, 16, 210)")
        self._log_lay = QVBoxLayout(self._log_card)
        self._log_lay.setContentsMargins(12, 10, 12, 10)
        self._log_lay.setSpacing(4)
        self._log_card.hide()
        bl.addWidget(self._log_card)
        bl.addStretch()

        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sc.setStyleSheet("QScrollArea { background: transparent; border: none; }" + scroll_css())
        sc.viewport().setStyleSheet("background: transparent;")
        root.addWidget(sc, 1)

        foot = QHBoxLayout()
        conn_b = QPushButton("CONNECT / DISCONNECT PHONE")
        conn_b.setFixedHeight(32)
        conn_b.setStyleSheet(btn_css("dim"))
        conn_b.clicked.connect(self._open_wizard)
        foot.addWidget(conn_b)
        close_b = QPushButton("CLOSE")
        close_b.setFixedHeight(32)
        close_b.setStyleSheet(btn_css("dim"))
        close_b.clicked.connect(self.hide)
        foot.addWidget(close_b)
        root.addLayout(foot)

        self._refresh_log()
        self.resize(self._OW, 620)

    def _on_toggle(self, key: str, val: bool) -> None:
        remotemode.set_phone_control(**{key: bool(val)})
        if key == "master":
            self._notice.setText(
                "Your phone can reach this computer again." if val
                else "Done: nothing from the phone reaches this computer now."
            )
            self._notice.setStyleSheet(f"color: {C.GREEN if val else C.ACC2}; background: transparent;")
            self._notice.show()

    def _open_wizard(self) -> None:
        par = self.parentWidget()
        win = par.window() if par is not None else None
        opener = getattr(win, "_open_named_panel", None)
        if callable(opener):
            self.hide()
            opener("phone")

    def _stop_all(self) -> None:
        remotemode.stop_everything()
        for cb in self._checks.values():
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        self._notice.setText("Done: nothing from the phone reaches this computer now.")
        self._notice.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._notice.show()

    def _toggle_log(self) -> None:
        self._log_open = not self._log_open
        self._log_card.setVisible(self._log_open)
        self._log_toggle.setText(
            ("▾  Recent steps from the phone  (Hide)" if self._log_open
             else "▸  Recent steps from the phone  (Show)")
        )
        if self._log_open:
            self._refresh_log()

    def _refresh_log(self) -> None:
        while self._log_lay.count():
            it = self._log_lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        note = QLabel(
            "Only which tool ran, when and how it ended is kept — never what was said. "
            "Kept on this computer for 90 days."
        )
        note.setWordWrap(True)
        note.setFont(px_font(9))
        note.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        self._log_lay.addWidget(note)
        rows = remotelog.recent(40)
        if not rows:
            empty = QLabel("Nothing yet.")
            empty.setFont(px_font(10))
            empty.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
            self._log_lay.addWidget(empty)
            return
        labels = {
            "ran": ("done", C.GREEN),
            "asked": ("asked on the phone", C.PRI),
            "confirmed": ("confirmed", C.GREEN),
            "cancelled": ("cancelled", C.TEXT_DIM),
            "refused": ("refused", "#ff7777"),
            "not-asked": ("not done", C.ACC2),
        }
        for r in rows[:20]:
            ts = time.strftime("%m-%d %H:%M", time.localtime(r.get("at", 0)))
            out_txt, col = labels.get(r.get("outcome", ""), (str(r.get("outcome", "")), C.TEXT_DIM))
            row = QHBoxLayout()
            l1 = QLabel(f"{ts}  ·  {r.get('tool', '')} ({r.get('action', '')})")
            l1.setFont(px_font(9))
            l1.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
            row.addWidget(l1, 1)
            l2 = QLabel(out_txt)
            l2.setFont(px_font(9, QFont.Weight.Bold))
            l2.setStyleSheet(f"color: {col}; background: transparent; border: none;")
            row.addWidget(l2)
            rw = QWidget()
            rw.setStyleSheet("background: transparent; border: none;")
            rw.setLayout(row)
            self._log_lay.addWidget(rw)
