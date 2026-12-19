"""gui/remote_panel.py — Torvis-style Remote Mode cards, power diagnostics,
Turn-Screen-Off button, and collapsible Advanced Wake-on-LAN / Smart Plug setup.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QRadioButton, QScrollArea, QVBoxLayout, QWidget,
)

from core import awake, park, remotemode, smartplug, upnp
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C
from memory.config_manager import get_smart_plug

_INPUT_CSS = (
    f"QLineEdit {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; "
    f"border-radius: 3px; padding: 5px 8px; }}"
    f"QLineEdit:focus {{ border-color: {C.PRI}; }}"
)


def _card(bg: str = "rgba(0, 18, 28, 175)", border: str | None = None) -> QFrame:
    f = QFrame()
    f.setObjectName("HudCard")
    f.setStyleSheet(f"QFrame#HudCard {{ background: {bg}; border: 1px solid {border or C.BORDER}; border-radius: 4px; }}")
    return f


class RemoteModeOverlay(QWidget):
    _OW = 640

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"RemoteModeOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        cfg = remotemode.settings()

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        hdr_row = QHBoxLayout()
        hdr = QLabel("REMOTE MODE")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        hdr_row.addWidget(hdr)
        hdr_row.addStretch()
        self._awake_pill = QLabel("")
        self._awake_pill.setFont(hud_font(8, QFont.Weight.Bold))
        hdr_row.addWidget(self._awake_pill)
        root.addLayout(hdr_row)

        why = QLabel("Reach this computer from your phone while you are away.")
        why.setWordWrap(True)
        why.setFont(px_font(11))
        why.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(why)

        self._status = QLabel("")
        self._status.setWordWrap(True)
        self._status.setFont(px_font(10))
        self._status.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._status.hide()
        root.addWidget(self._status)

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 14, 0)
        bl.setSpacing(8)

        # ── Power behavior card ──
        mc = _card()
        ml = QVBoxLayout(mc)
        ml.setContentsMargins(14, 12, 14, 12)
        ml.setSpacing(6)
        mt = QLabel("KEEP THIS COMPUTER AWAKE")
        mt.setFont(hud_font(9, QFont.Weight.Bold))
        mt.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        ml.addWidget(mt)

        rb_css = f"QRadioButton {{ color: {C.TEXT}; background: transparent; border: none; spacing: 8px; }}"
        mg = QButtonGroup(self)
        modes = [
            ("ready", "Stays ready (recommended — keeps awake; screen can still turn off)"),
            ("sleep", "Sleeps, and phone can wake it"),
            ("off", "Behaves as usual (OS sleep settings)"),
        ]
        cur_m = str(cfg.get("mode", "off"))
        for val, label in modes:
            rb = QRadioButton(label)
            rb.setFont(px_font(10))
            rb.setStyleSheet(rb_css)
            rb.setChecked(cur_m == val)
            rb.toggled.connect(lambda on, v=val: on and self._on_mode(v))
            mg.addButton(rb)
            ml.addWidget(rb)

        self._lock_cb = QCheckBox("Lock screen when turning the screen off from your phone")
        self._lock_cb.setFont(px_font(10))
        self._lock_cb.setChecked(bool(cfg.get("lock_on_off", True)))
        self._lock_cb.setStyleSheet(f"QCheckBox {{ color: {C.TEXT_DIM}; background: transparent; border: none; spacing: 8px; padding-top: 4px; }}")
        self._lock_cb.toggled.connect(lambda v: remotemode.save_remote_mode(lock_on_off=bool(v)))
        ml.addWidget(self._lock_cb)

        scr_b = QPushButton("TURN THE SCREEN OFF NOW")
        scr_b.setFixedHeight(30)
        scr_b.setStyleSheet(btn_css("dim"))
        scr_b.clicked.connect(self._screen_off)
        ml.addWidget(scr_b)
        bl.addWidget(mc)

        # ── Switching it off and on from your phone card ──
        pc = _card()
        pl = QVBoxLayout(pc)
        pl.setContentsMargins(14, 12, 14, 12)
        pl.setSpacing(6)
        pt = QLabel("SWITCHING IT OFF AND ON FROM YOUR PHONE")
        pt.setFont(hud_font(9, QFont.Weight.Bold))
        pt.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        pl.addWidget(pt)

        self._diag_lbl = QLabel("Not checked yet — press “Get it ready” to check sleep/wake timers and your router.")
        self._diag_lbl.setWordWrap(True)
        self._diag_lbl.setFont(px_font(10))
        self._diag_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        pl.addWidget(self._diag_lbl)

        prow = QHBoxLayout()
        prep_b = QPushButton("GET IT READY")
        prep_b.setFixedHeight(30)
        prep_b.setStyleSheet(btn_css("primary"))
        prep_b.clicked.connect(self._run_check)
        prow.addWidget(prep_b)
        park_b = QPushButton("TURN OFF NOW (PHONE CAN WAKE)")
        park_b.setFixedHeight(30)
        park_b.setStyleSheet(btn_css("dim"))
        park_b.clicked.connect(lambda: self._msg(
            "Going to sleep…" if remotemode.shutdown_now(hibernate=True)
            else "Sleep could not be started on this system.", C.ACC2))
        prow.addWidget(park_b)
        pl.addLayout(prow)
        bl.addWidget(pc)

        # ── Collapsible Advanced section (Wake-on-LAN & Smart Plug) ──
        self._adv_btn = QPushButton("▸  Advanced settings  (Wake-on-LAN & Smart plug)")
        self._adv_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._adv_btn.setFont(px_font(10))
        self._adv_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {C.TEXT_DIM}; border: none; text-align: left; padding: 6px 0; }}"
            f"QPushButton:hover {{ color: {C.PRI}; }}"
        )
        self._adv_btn.clicked.connect(self._toggle_adv)
        bl.addWidget(self._adv_btn)

        self._adv_box = _card("rgba(0, 12, 18, 200)")
        al = QVBoxLayout(self._adv_box)
        al.setContentsMargins(14, 12, 14, 12)
        al.setSpacing(6)

        wt = QLabel("WAKE-ON-LAN")
        wt.setFont(hud_font(8, QFont.Weight.Bold))
        wt.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        al.addWidget(wt)
        self._mac = QLineEdit(cfg.get("wake_mac") or remotemode.local_mac())
        self._mac.setPlaceholderText("MAC address (e.g. AA:BB:CC:DD:EE:FF)")
        self._host = QLineEdit(cfg.get("wake_host") or "")
        self._host.setPlaceholderText("Your home's public IP or dynamic DNS name")
        self._port = QLineEdit(str(cfg.get("wake_port") or 9))
        self._port.setPlaceholderText("UDP port (default 9)")
        for inp in (self._mac, self._host, self._port):
            inp.setFixedHeight(30)
            inp.setStyleSheet(_INPUT_CSS)
            al.addWidget(inp)
        btn_wol = QPushButton("SAVE WAKE-ON-LAN")
        btn_wol.setFixedHeight(28)
        btn_wol.setStyleSheet(btn_css("dim"))
        btn_wol.clicked.connect(self._save_wol)
        al.addWidget(btn_wol)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {C.BORDER}; margin: 4px 0;")
        al.addWidget(sep)

        st = QLabel("SMART PLUG OR HOME HUB")
        st.setFont(hud_font(8, QFont.Weight.Bold))
        st.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        al.addWidget(st)
        plug = get_smart_plug()
        self._plug_kind = QComboBox()
        for k in smartplug.KINDS:
            self._plug_kind.addItem(k, k)
        if plug.get("kind"):
            pi = self._plug_kind.findData(plug["kind"])
            if pi >= 0:
                self._plug_kind.setCurrentIndex(pi)
        self._plug_kind.setFixedHeight(30)
        self._plug_kind.setStyleSheet(
            f"QComboBox {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; padding: 4px 8px; }}"
        )
        al.addWidget(self._plug_kind)

        self._plug_on = QLineEdit(str(plug.get("on_url") or plug.get("device_id") or ""))
        self._plug_on.setPlaceholderText("ON webhook URL (https://…) or Device ID")
        self._plug_off = QLineEdit(str(plug.get("off_url") or ""))
        self._plug_off.setPlaceholderText("OFF webhook URL (optional)")
        self._plug_tok = QLineEdit(str(plug.get("token") or plug.get("auth_key") or ""))
        self._plug_tok.setEchoMode(QLineEdit.EchoMode.Password)
        self._plug_tok.setPlaceholderText("API token / auth key (if required)")
        for inp in (self._plug_on, self._plug_off, self._plug_tok):
            inp.setFixedHeight(30)
            inp.setStyleSheet(_INPUT_CSS)
            al.addWidget(inp)
        btn_plug = QPushButton("SAVE SMART PLUG")
        btn_plug.setFixedHeight(28)
        btn_plug.setStyleSheet(btn_css("primary"))
        btn_plug.clicked.connect(self._save_plug)
        al.addWidget(btn_plug)

        self._adv_box.hide()
        bl.addWidget(self._adv_box)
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

        self._refresh_pill()
        self.resize(self._OW, 590)

    def _refresh_pill(self) -> None:
        held = awake.held()
        col = C.GREEN if held else C.TEXT_DIM
        self._awake_pill.setText("NOW: KEPT AWAKE" if held else "NOW: MAY SLEEP AS USUAL")
        self._awake_pill.setStyleSheet(
            f"color: {col}; background: transparent; border: 1px solid {col}; "
            f"border-radius: 3px; padding: 2px 8px;"
        )

    def _msg(self, txt: str, color: str | None = None) -> None:
        self._status.setText(txt)
        self._status.setStyleSheet(f"color: {color or C.ACC2}; background: transparent;")
        self._status.show()

    def _toggle_adv(self) -> None:
        show = not self._adv_box.isVisible()
        self._adv_box.setVisible(show)
        self._adv_btn.setText(("▾  " if show else "▸  ") + "Advanced settings  (Wake-on-LAN & Smart plug)")

    def _on_mode(self, mode: str) -> None:
        remotemode.set_mode(mode)
        self._refresh_pill()
        self._msg(f"Remote mode set to {mode}.", C.GREEN)

    def _screen_off(self) -> None:
        ok = remotemode.screen_off_now()
        self._msg("Turning screen off…" if ok else "The screen could not be turned off from here.",
                  C.PRI if ok else "#ff8888")

    def _run_check(self) -> None:
        caps = park.capabilities()
        net = upnp.probe(timeout=1.5)
        lines = [
            f"Sleep & wake timers: {'supported' if caps.get('supported') else 'not supported on this computer'}",
            f"Router UPnP: {'available' if net.get('upnp') else 'not detected'}",
            f"Public IP / CGNAT: {'behind CGNAT (use smart plug or cloud)' if net.get('cgnat') else 'direct OK'}",
            f"Local MAC: {remotemode.local_mac() or 'not detected'}",
        ]
        self._diag_lbl.setText("\n".join(lines))
        self._diag_lbl.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")

    def _save_wol(self) -> None:
        try:
            remotemode.save_wol(self._host.text(), int(self._port.text() or 9), self._mac.text())
            self._msg("Wake-on-LAN saved.", C.GREEN)
        except Exception as e:
            self._msg(str(e), "#ff8888")

    def _save_plug(self) -> None:
        kind = self._plug_kind.currentData() or "link"
        cfg = {"kind": kind}
        val = self._plug_on.text().strip()
        if kind == "link":
            cfg["on_url"] = val
            cfg["off_url"] = self._plug_off.text().strip()
        else:
            cfg["device_id"] = val
            cfg["token"] = self._plug_tok.text().strip()
        try:
            remotemode.save_plug(cfg)
            self._msg("Smart plug saved.", C.GREEN)
        except Exception as e:
            self._msg(str(e), "#ff8888")
