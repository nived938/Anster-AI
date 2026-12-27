"""gui/phone_wizard.py — Connect JARVIS Phone App (E2EE QR) or Private Telegram Bot (@BotFather)."""
from __future__ import annotations

import io
import threading

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QStackedWidget, QVBoxLayout, QWidget,
)

from core import phone, phone_manual, phoneapp
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C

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


def _make_qr_pixmap(text: str, size: int = 200) -> QPixmap | None:
    try:
        import qrcode
        img = qrcode.make(text)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        pm = QPixmap()
        pm.loadFromData(buf.getvalue())
        return pm.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)
    except Exception as e:
        print(f"[Phone] QR could not be drawn: {e}")
        return None


class PhoneWizardOverlay(QWidget):
    """Step-by-step phone pairing wizard matching JARVIS's calm card layout."""

    _tg_checked = pyqtSignal(dict)
    _tg_paired = pyqtSignal(dict)
    _OW = 620

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"PhoneWizardOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        self._stop_poll = threading.Event()
        self._tg_token = ""
        self._tg_meta: dict = {}
        self._tg_code = ""
        self._confirm_disc = False

        self._tg_checked.connect(self._on_tg_checked)
        self._tg_paired.connect(self._on_tg_paired)

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        hdr = QLabel("CONNECT YOUR PHONE")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        root.addWidget(hdr)

        intro = QLabel(
            "Talk to JARVIS from your phone and get answers, files, and screen pictures "
            "wherever you are. Only you can talk to it."
        )
        intro.setWordWrap(True)
        intro.setFont(px_font(11))
        intro.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(intro)

        # Connected state summary card
        self._conn_card = _card("rgba(0, 38, 24, 185)", C.GREEN)
        self._conn_lay = QVBoxLayout(self._conn_card)
        self._conn_lay.setContentsMargins(14, 10, 14, 10)
        self._conn_lay.setSpacing(6)
        root.addWidget(self._conn_card)

        # Mode switcher tabs
        tab_row = QHBoxLayout()
        tab_row.setSpacing(6)
        self._tab_app = QPushButton("JARVIS PHONE APP (E2EE)")
        self._tab_tg = QPushButton("PRIVATE TELEGRAM BOT")
        for idx, b in enumerate((self._tab_app, self._tab_tg)):
            b.setCheckable(True)
            b.setFixedHeight(32)
            b.setFont(hud_font(8, QFont.Weight.Bold))
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c=False, i=idx: self._select_tab(i))
            tab_row.addWidget(b, 1)
        root.addLayout(tab_row)

        self._msg = QLabel("")
        self._msg.setWordWrap(True)
        self._msg.setFont(px_font(10))
        self._msg.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._msg.hide()
        root.addWidget(self._msg)

        # Scrollable stack
        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_app_page())
        self._stack.addWidget(self._build_tg_page())

        sc = QScrollArea()
        sc.setWidget(self._stack)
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

        self._select_tab(0)
        self._refresh_connected()
        self.resize(self._OW, 610)

    def _build_app_page(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        pl = QVBoxLayout(page)
        pl.setContentsMargins(0, 4, 4, 0)
        pl.setSpacing(10)

        c1 = _card()
        l1 = QVBoxLayout(c1)
        l1.setContentsMargins(14, 12, 14, 12)
        l1.setSpacing(6)
        t1 = QLabel("STEP 1 · START ENCRYPTED LINK")
        t1.setFont(hud_font(9, QFont.Weight.Bold))
        t1.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        l1.addWidget(t1)
        n1 = QLabel(
            "Starts JARVIS's local E2EE LockBox (X25519 + HKDF-SHA256 + ChaCha20-Poly1305) "
            "and generates a one-time pairing QR code for the JARVIS mobile app."
        )
        n1.setWordWrap(True)
        n1.setFont(px_font(10))
        n1.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        l1.addWidget(n1)

        btn_app = QPushButton("SHOW THE QR CODE")
        btn_app.setFixedHeight(34)
        btn_app.setFont(hud_font(9, QFont.Weight.Bold))
        btn_app.setStyleSheet(btn_css("primary"))
        btn_app.clicked.connect(self._start_phone_app)
        l1.addWidget(btn_app)
        pl.addWidget(c1)

        self._qr_card = _card("rgba(0, 12, 18, 220)", C.PRI_DIM)
        ql = QVBoxLayout(self._qr_card)
        ql.setContentsMargins(14, 14, 14, 14)
        ql.setSpacing(8)

        ep_lbl = QLabel("Connection address (same Wi-Fi LAN or Tailscale):")
        ep_lbl.setFont(px_font(9))
        ep_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        ql.addWidget(ep_lbl)

        self._ep_combo = QComboBox()
        self._ep_combo.setStyleSheet(
            f"QComboBox {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; padding: 4px 8px; }}"
        )
        self._ep_combo.currentIndexChanged.connect(self._rebuild_qr)
        ql.addWidget(self._ep_combo)

        self._app_qr = QLabel()
        self._app_qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._app_qr.setStyleSheet("background: #ffffff; padding: 8px; border-radius: 6px;")
        ql.addWidget(self._app_qr, alignment=Qt.AlignmentFlag.AlignCenter)

        self._qr_meta = QLabel("")
        self._qr_meta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._qr_meta.setWordWrap(True)
        self._qr_meta.setFont(px_font(10))
        self._qr_meta.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        ql.addWidget(self._qr_meta)

        copy_b = QPushButton("COPY PAIRING LINK")
        copy_b.setFixedHeight(28)
        copy_b.setStyleSheet(btn_css("dim"))
        copy_b.clicked.connect(lambda: (
            QApplication.clipboard().setText(getattr(self, "_last_qr_text", "")),
            self._set_msg("Pairing payload copied to clipboard.", C.GREEN),
        ))
        ql.addWidget(copy_b)
        self._qr_card.hide()
        pl.addWidget(self._qr_card)
        self._pair_watch = QTimer(self)
        self._pair_watch.setInterval(1200)
        self._pair_watch.timeout.connect(self._check_pair_status)
        self._was_paired = phoneapp.is_paired()
        pl.addStretch()
        return page

    def _build_tg_page(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        pl = QVBoxLayout(page)
        pl.setContentsMargins(0, 4, 4, 0)
        pl.setSpacing(10)

        c1 = _card()
        l1 = QVBoxLayout(c1)
        l1.setContentsMargins(14, 12, 14, 12)
        l1.setSpacing(6)
        t1 = QLabel("STEP 1 · CREATE YOUR OWN PRIVATE BOT")
        t1.setFont(hud_font(9, QFont.Weight.Bold))
        t1.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        l1.addWidget(t1)
        s1 = QLabel(
            "In Telegram, open @BotFather → send /newbot → pick a name and username "
            "ending in 'bot'. Paste the token it gives you below."
        )
        s1.setWordWrap(True)
        s1.setFont(px_font(10))
        s1.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        l1.addWidget(s1)

        self._token_in = QLineEdit()
        self._token_in.setEchoMode(QLineEdit.EchoMode.Password)
        self._token_in.setPlaceholderText("123456789:AAH... (from @BotFather)")
        self._token_in.setFixedHeight(34)
        self._token_in.setStyleSheet(_INPUT_CSS)
        l1.addWidget(self._token_in)

        chk_btn = QPushButton("CHECK TOKEN && CREATE QR CODE")
        chk_btn.setFixedHeight(34)
        chk_btn.setFont(hud_font(9, QFont.Weight.Bold))
        chk_btn.setStyleSheet(btn_css("primary"))
        chk_btn.clicked.connect(self._check_tg_token)
        l1.addWidget(chk_btn)
        pl.addWidget(c1)

        self._tg_card = _card("rgba(0, 12, 18, 220)", C.PRI_DIM)
        tl = QVBoxLayout(self._tg_card)
        tl.setContentsMargins(14, 12, 14, 12)
        tl.setSpacing(8)
        t2 = QLabel("STEP 2 · SCAN WITH YOUR PHONE & PRESS START")
        t2.setFont(hud_font(9, QFont.Weight.Bold))
        t2.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        tl.addWidget(t2)

        self._tg_qr = QLabel()
        self._tg_qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._tg_qr.setStyleSheet("background: #ffffff; padding: 8px; border-radius: 6px;")
        tl.addWidget(self._tg_qr, alignment=Qt.AlignmentFlag.AlignCenter)

        self._tg_wait = QLabel("Waiting for your phone…")
        self._tg_wait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._tg_wait.setWordWrap(True)
        self._tg_wait.setFont(px_font(10))
        self._tg_wait.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
        tl.addWidget(self._tg_wait)
        self._tg_card.hide()
        pl.addWidget(self._tg_card)
        pl.addStretch()
        return page

    def _select_tab(self, idx: int) -> None:
        self._stack.setCurrentIndex(idx)
        for i, b in enumerate((self._tab_app, self._tab_tg)):
            active = i == idx
            b.setChecked(active)
            b.setStyleSheet(
                f"QPushButton {{ background: {C.PRI_GHO if active else 'transparent'}; "
                f"color: {C.PRI if active else C.TEXT_DIM}; "
                f"border: 1px solid {C.PRI if active else C.BORDER}; border-radius: 3px; }}"
            )

    def _set_msg(self, txt: str, color: str | None = None) -> None:
        if not txt:
            self._msg.hide()
            return
        self._msg.setText(txt)
        self._msg.setStyleSheet(f"color: {color or C.ACC2}; background: transparent;")
        self._msg.show()

    def _refresh_connected(self) -> None:
        while self._conn_lay.count():
            it = self._conn_lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        info = phone.summary()
        if not info.get("linked"):
            self._conn_card.hide()
            return
        self._conn_card.show()
        row = QHBoxLayout()
        kind = "JARVIS Phone App (E2EE)" if info["kind"] == "app" else f"Telegram (@{info.get('bot_username') or 'bot'})"
        lbl = QLabel(f"✓  CONNECTED · {kind}")
        lbl.setFont(hud_font(9, QFont.Weight.Bold))
        lbl.setStyleSheet(f"color: {C.GREEN}; background: transparent; border: none;")
        row.addWidget(lbl, 1)

        if not self._confirm_disc:
            if info["kind"] == "app" and phoneapp.running():
                rb = QPushButton("TEST RING")
                rb.setFixedSize(88, 26)
                rb.setStyleSheet(btn_css("primary"))
                rb.clicked.connect(lambda: (
                    phoneapp.test_ring("JARVIS", "Test ring from your desktop."),
                    self._set_msg("Ring alert queued for your phone.", C.GREEN),
                ))
                row.addWidget(rb)
            db = QPushButton("DISCONNECT")
            db.setFixedSize(96, 26)
            db.setStyleSheet(btn_css("dim"))
            db.clicked.connect(lambda: self._ask_disconnect(True))
            row.addWidget(db)
            self._conn_lay.addLayout(row)
        else:
            self._conn_lay.addLayout(row)
            wrow = QHBoxLayout()
            wl = QLabel("Disconnect this phone and clear its local link keys?")
            wl.setFont(px_font(9))
            wl.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
            wrow.addWidget(wl, 1)
            yb = QPushButton("YES, DISCONNECT")
            yb.setFixedSize(120, 26)
            yb.setStyleSheet(
                "QPushButton { background: rgba(180,30,30,0.3); color: #ff8888; "
                "border: 1px solid #ff5555; border-radius: 3px; }"
            )
            yb.clicked.connect(self._do_disconnect)
            wrow.addWidget(yb)
            nb = QPushButton("CANCEL")
            nb.setFixedSize(64, 26)
            nb.setStyleSheet(btn_css("dim"))
            nb.clicked.connect(lambda: self._ask_disconnect(False))
            wrow.addWidget(nb)
            self._conn_lay.addLayout(wrow)

        sub = QLabel(
            f"Linked owner: {info.get('owner_name') or 'You'}  ·  "
            f"Phone Control is {'ON' if info.get('master') else 'OFF (change in Setup → Phone Control)'}"
        )
        sub.setWordWrap(True)
        sub.setFont(px_font(9))
        sub.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        self._conn_lay.addWidget(sub)

    def _ask_disconnect(self, ask: bool) -> None:
        self._confirm_disc = ask
        self._refresh_connected()

    def _do_disconnect(self) -> None:
        self._stop_poll.set()
        phone.disconnect(wipe_local=True)
        self._confirm_disc = False
        self._qr_card.hide()
        self._tg_card.hide()
        self._set_msg("Phone disconnected.", C.TEXT_DIM)
        self._refresh_connected()

    def _start_phone_app(self) -> None:
        try:
            res = phoneapp.start(lan=True)
            eps = res.get("endpoints") or phoneapp.detect_endpoints(int(res.get("port") or 0))
            self._ep_combo.blockSignals(True)
            self._ep_combo.clear()
            for e in eps:
                self._ep_combo.addItem(f"{e['label']} — {e['url']}", e["url"])
            self._ep_combo.blockSignals(False)
            self._rebuild_qr()
            self._qr_card.show()
            self._was_paired = phoneapp.is_paired()
            self._pair_watch.start()
            self._set_msg("E2EE LockBox ready on LAN/Tailscale — scan the QR with the JARVIS app.", C.GREEN)
            self._refresh_connected()
        except Exception as e:
            self._set_msg(f"Could not start phone app backend: {e}", "#ff8888")

    def _rebuild_qr(self) -> None:
        ep = str(self._ep_combo.currentData() or "")
        payload = phoneapp.pairing_qr_text(ep)
        self._last_qr_text = payload
        pm = _make_qr_pixmap(payload, 200)
        if pm:
            self._app_qr.setPixmap(pm)
        self._qr_meta.setText(
            f"Scan with the JARVIS mobile app.\nPrimary endpoint: {ep or 'auto'}\n"
            f"Link encrypted with X25519 + ChaCha20-Poly1305."
        )

    def _check_pair_status(self) -> None:
        now = phoneapp.is_paired()
        if now and not self._was_paired:
            self._was_paired = True
            self._set_msg("Phone paired end-to-end encrypted!", C.GREEN)
            self._refresh_connected()
            self._pair_watch.stop()

    def _check_tg_token(self) -> None:
        tok = phone_manual.clean_token(self._token_in.text())
        if not tok:
            self._set_msg("That doesn't look like a valid @BotFather token.", "#ff8888")
            return
        self._set_msg("Checking token with Telegram…", C.PRI_DIM)

        def _work() -> None:
            meta = phone_manual.check_token(tok)
            self._tg_checked.emit({"ok": bool(meta), "token": tok, "meta": meta or {}})

        threading.Thread(target=_work, name="tg-check", daemon=True).start()

    def _on_tg_checked(self, data: dict) -> None:
        if not data.get("ok"):
            self._set_msg("Telegram did not accept that token. Check it and try again.", "#ff8888")
            return
        self._tg_token = data["token"]
        self._tg_meta = data["meta"]
        self._tg_code = phone_manual.new_code()
        link = phone_manual.start_link(self._tg_meta.get("username", ""), self._tg_code)
        pm = _make_qr_pixmap(link, 200)
        if pm:
            self._tg_qr.setPixmap(pm)
        self._tg_wait.setText(
            f"Bot @{self._tg_meta.get('username', '')} ready.\n"
            f"Scan the QR code and tap Start in Telegram (code {self._tg_code}). Waiting…"
        )
        self._tg_card.show()
        self._set_msg("")
        self._stop_poll.set()
        self._stop_poll = threading.Event()
        stop_ev = self._stop_poll
        tok, code = self._tg_token, self._tg_code

        def _poll() -> None:
            owner = phone_manual.wait_for_owner(tok, code, stop_ev, timeout=300.0)
            if owner and not stop_ev.is_set():
                self._tg_paired.emit(owner)

        threading.Thread(target=_poll, name="tg-pair", daemon=True).start()

    def _on_tg_paired(self, owner: dict) -> None:
        phone_manual.finish(self._tg_token, self._tg_meta, owner)
        self._tg_wait.setText(f"✓ Paired with {owner.get('name', 'your phone')}!")
        self._tg_wait.setStyleSheet(f"color: {C.GREEN}; background: transparent; border: none;")
        self._set_msg("Your private Telegram bot is connected!", C.GREEN)
        self._refresh_connected()

    def hideEvent(self, ev) -> None:
        self._stop_poll.set()
        if hasattr(self, "_pair_watch"):
            self._pair_watch.stop()
        super().hideEvent(ev)
