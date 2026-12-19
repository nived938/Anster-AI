"""gui/apps_panel.py — Connected Apps (MCP) overlay with live MCP Registry search,
trust/publisher badges, connection options, API-key/sign-in setup, two-step remove,
and collapsible Advanced URL/JSON import.
"""
from __future__ import annotations

import threading

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QTextEdit, QVBoxLayout, QWidget,
)

from core.connected_apps import registry, service
from gui.style import btn_css, hud_font, px_font, scroll_css
from gui.theme import C

_INPUT_CSS = (
    f"QLineEdit {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; "
    f"border-radius: 3px; padding: 6px 10px; }}"
    f"QLineEdit:focus {{ border-color: {C.PRI}; }}"
)
_COMBO_CSS = (
    f"QComboBox {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; "
    f"border-radius: 3px; padding: 4px 8px; }}"
    f"QComboBox QAbstractItemView {{ background: #000d12; color: {C.TEXT}; "
    f"selection-background-color: {C.PRI_GHO}; border: 1px solid {C.BORDER}; }}"
)
_QUICK_APPS = ("Canva", "Figma", "Notion", "GitHub", "Linear", "Stripe", "Supabase")


def _card_frame(bg: str = "rgba(0, 18, 28, 170)", border: str | None = None) -> QFrame:
    f = QFrame()
    f.setStyleSheet(
        f"QFrame {{ background: {bg}; border: 1px solid {border or C.BORDER}; border-radius: 4px; }}"
    )
    return f


class AppsPanelOverlay(QWidget):
    """Searchable MCP Connected Apps manager styled after JARVIS HUD."""

    _search_done = pyqtSignal(str, list, str)   # query, results, error
    _connect_done = pyqtSignal(str, dict)       # key, result
    _probe_done = pyqtSignal(int, dict)         # probe seq, auth info
    _OW = 680

    def __init__(self, parent=None, initial_search: str = ""):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"AppsPanelOverlay {{ background: rgba(0, 6, 10, 248); border: 1px solid {C.BORDER_B}; }}"
        )
        self.setFixedWidth(self._OW)
        self._selected_cand: dict | None = None
        self._confirm_remove: str = ""
        self._search_seq = 0
        self._probe_seq = 0
        self._probe_meta: dict | None = None
        self._search_done.connect(self._on_search_done)
        self._connect_done.connect(self._on_connect_done)
        self._probe_done.connect(self._on_probe_done)

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 16)
        root.setSpacing(10)

        # Header
        hdr_row = QHBoxLayout()
        hdr = QLabel("CONNECTED APPS")
        hdr.setFont(hud_font(13, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        hdr_row.addWidget(hdr)
        hdr_row.addStretch()
        tag = QLabel("MCP")
        tag.setFont(hud_font(8, QFont.Weight.Bold))
        tag.setStyleSheet(
            f"color: {C.PRI}; background: {C.PRI_GHO}; border: 1px solid {C.PRI_DIM}; "
            f"border-radius: 3px; padding: 2px 7px;"
        )
        hdr_row.addWidget(tag)
        root.addLayout(hdr_row)

        why = QLabel(
            "Connect apps you use, and JARVIS can work in them. Anything that changes "
            "something there asks you first."
        )
        why.setWordWrap(True)
        why.setFont(px_font(11))
        why.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        root.addWidget(why)

        # Search bar
        srow = QHBoxLayout()
        srow.setSpacing(8)
        self._search = QLineEdit()
        self._search.setPlaceholderText("App name, for example Canva, Notion or GitHub")
        self._search.setFont(px_font(11))
        self._search.setFixedHeight(36)
        self._search.setStyleSheet(_INPUT_CSS)
        self._search.returnPressed.connect(self._run_search)
        srow.addWidget(self._search, 1)

        self._search_btn = QPushButton("SEARCH")
        self._search_btn.setFixedSize(96, 36)
        self._search_btn.setFont(hud_font(9, QFont.Weight.Bold))
        self._search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._search_btn.setStyleSheet(btn_css("primary") + "QPushButton { padding: 0 6px; }")
        self._search_btn.clicked.connect(self._run_search)
        srow.addWidget(self._search_btn)
        root.addLayout(srow)

        # Popular quick-search chips
        chips = QHBoxLayout()
        chips.setSpacing(5)
        pop_lbl = QLabel("POPULAR:")
        pop_lbl.setFont(hud_font(7, QFont.Weight.Bold))
        pop_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        chips.addWidget(pop_lbl)
        for name in _QUICK_APPS:
            cb = QPushButton(name)
            cb.setFixedHeight(22)
            cb.setFont(px_font(9))
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb.setStyleSheet(
                f"QPushButton {{ background: transparent; color: {C.TEXT_MED}; "
                f"border: 1px solid {C.BORDER}; border-radius: 3px; padding: 0 8px; }}"
                f"QPushButton:hover {{ color: {C.PRI}; border-color: {C.PRI_DIM}; background: {C.PRI_GHO}; }}"
            )
            cb.clicked.connect(lambda _c=False, n=name: self._quick_search(n))
            chips.addWidget(cb)
        chips.addStretch()
        root.addLayout(chips)

        # Status line
        self._msg = QLabel("")
        self._msg.setWordWrap(True)
        self._msg.setFont(px_font(10))
        self._msg.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self._msg.hide()
        root.addWidget(self._msg)

        # Scrollable main body (FOUND results + Setup box + YOUR APPS + Advanced)
        self._body = QWidget()
        self._body.setStyleSheet("background: transparent;")
        self._bl = QVBoxLayout(self._body)
        self._bl.setContentsMargins(0, 0, 14, 0)
        self._bl.setSpacing(8)

        # ── FOUND section ──
        self._found_hdr = QLabel("SUGGESTED APPS")
        self._found_hdr.setFont(hud_font(8, QFont.Weight.Bold))
        self._found_hdr.setStyleSheet(f"color: {C.PRI_DIM}; background: transparent; padding-top: 2px;")
        self._bl.addWidget(self._found_hdr)

        self._found_box = QWidget()
        self._found_box.setStyleSheet("background: transparent;")
        self._found_lay = QVBoxLayout(self._found_box)
        self._found_lay.setContentsMargins(0, 0, 0, 0)
        self._found_lay.setSpacing(6)
        self._bl.addWidget(self._found_box)

        # ── Selected-app connect detail box ──
        self._setup_card = _card_frame("rgba(0, 26, 38, 220)", C.PRI_DIM)
        self._setup_lay = QVBoxLayout(self._setup_card)
        self._setup_lay.setContentsMargins(12, 10, 12, 10)
        self._setup_lay.setSpacing(6)
        self._setup_card.hide()
        self._bl.addWidget(self._setup_card)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {C.BORDER}; margin: 4px 0;")
        self._bl.addWidget(sep)

        # ── YOUR APPS section ──
        yours_hdr = QLabel("YOUR APPS")
        yours_hdr.setFont(hud_font(8, QFont.Weight.Bold))
        yours_hdr.setStyleSheet(f"color: {C.PRI_DIM}; background: transparent;")
        self._bl.addWidget(yours_hdr)

        self._yours_box = QWidget()
        self._yours_box.setStyleSheet("background: transparent;")
        self._yours_lay = QVBoxLayout(self._yours_box)
        self._yours_lay.setContentsMargins(0, 0, 0, 0)
        self._yours_lay.setSpacing(6)
        self._bl.addWidget(self._yours_box)

        # ── Collapsible Advanced URL / JSON section ──
        self._adv_btn = QPushButton("▸  Advanced: connect by link or mcpServers JSON")
        self._adv_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._adv_btn.setFont(px_font(10))
        self._adv_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {C.TEXT_DIM}; border: none; "
            f"text-align: left; padding: 6px 0; }}"
            f"QPushButton:hover {{ color: {C.PRI}; }}"
        )
        self._adv_btn.clicked.connect(self._toggle_advanced)
        self._bl.addWidget(self._adv_btn)

        self._adv_box = _card_frame("rgba(0, 12, 18, 200)")
        al = QVBoxLayout(self._adv_box)
        al.setContentsMargins(12, 10, 12, 10)
        al.setSpacing(6)

        lrow = QHBoxLayout()
        self._link_in = QLineEdit()
        self._link_in.setPlaceholderText("https://… the address of the app's MCP server")
        self._link_in.setFixedHeight(32)
        self._link_in.setStyleSheet(_INPUT_CSS)
        lrow.addWidget(self._link_in, 1)
        add_url_b = QPushButton("ADD LINK")
        add_url_b.setFixedSize(84, 32)
        add_url_b.setStyleSheet(btn_css("primary"))
        add_url_b.clicked.connect(self._add_link)
        lrow.addWidget(add_url_b)
        al.addLayout(lrow)

        j_lbl = QLabel('Or paste the setup an app gives for AI assistants (JSON with "mcpServers"):')
        j_lbl.setWordWrap(True)
        j_lbl.setFont(px_font(9))
        j_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        al.addWidget(j_lbl)

        self._json_in = QTextEdit()
        self._json_in.setPlaceholderText('{"mcpServers": { "name": { "url": "https://..." } }}')
        self._json_in.setFixedHeight(78)
        self._json_in.setStyleSheet(
            f"QTextEdit {{ background: #000d12; color: {C.TEXT}; border: 1px solid {C.BORDER}; "
            f"border-radius: 3px; }}" + scroll_css()
        )
        al.addWidget(self._json_in)

        imp_btn = QPushButton("IMPORT mcpServers JSON")
        imp_btn.setFixedHeight(30)
        imp_btn.setStyleSheet(btn_css("dim"))
        imp_btn.clicked.connect(self._import_json)
        al.addWidget(imp_btn)

        self._adv_box.hide()
        self._bl.addWidget(self._adv_box)
        self._bl.addStretch()

        sc = QScrollArea()
        sc.setWidget(self._body)
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sc.setStyleSheet("QScrollArea { background: transparent; border: none; }" + scroll_css())
        sc.viewport().setStyleSheet("background: transparent;")
        root.addWidget(sc, 1)

        close_b = QPushButton("CLOSE")
        close_b.setFixedHeight(32)
        close_b.setFont(hud_font(9))
        close_b.setCursor(Qt.CursorShape.PointingHandCursor)
        close_b.setStyleSheet(btn_css("dim"))
        close_b.clicked.connect(self.hide)
        root.addWidget(close_b)

        self._refresh_yours()
        if initial_search:
            self._search.setText(initial_search)
            self._run_search()
        else:
            self._render_results(registry.search_curated("")[:6], header="POPULAR OFFICIAL APPS")
        self.resize(self._OW, 620)

    # ── Status helper ──
    def _set_msg(self, text: str, color: str | None = None) -> None:
        if not text:
            self._msg.hide()
            return
        self._msg.setText(text)
        self._msg.setStyleSheet(f"color: {color or C.ACC2}; background: transparent;")
        self._msg.show()

    def _clear_layout(self, lay: QVBoxLayout) -> None:
        while lay.count():
            it = lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _toggle_advanced(self) -> None:
        show = not self._adv_box.isVisible()
        self._adv_box.setVisible(show)
        self._adv_btn.setText(
            ("▾  " if show else "▸  ") + "Advanced: connect by link or mcpServers JSON"
        )

    def _quick_search(self, name: str) -> None:
        self._search.setText(name)
        self._run_search()

    # ── Live search ──
    def _run_search(self) -> None:
        q = self._search.text().strip()
        if not q:
            self._set_msg("")
            self._render_results(registry.search_curated("")[:6], header="POPULAR OFFICIAL APPS")
            return
        self._search_seq += 1
        seq = self._search_seq
        self._search_btn.setEnabled(False)
        self._set_msg("Searching the MCP registry… this can take a few seconds.", C.PRI_DIM)
        self._found_hdr.setText("SEARCHING…")

        def _work() -> None:
            hits, err = registry.search_live(q, limit=18)
            if seq == self._search_seq:
                self._search_done.emit(q, hits, err)

        threading.Thread(target=_work, name="mcp-search", daemon=True).start()

    def _on_search_done(self, query: str, hits: list, err: str) -> None:
        self._search_btn.setEnabled(True)
        if err and not hits:
            self._set_msg(f"The app list could not be reached. {err}", C.ACC2)
        elif err:
            self._set_msg(f"Showing built-in apps ({err}).", C.TEXT_DIM)
        elif not hits:
            self._set_msg(f'Nothing found for “{query}”. Try another name or Advanced link.', C.TEXT_DIM)
        else:
            self._set_msg("")
        self._render_results(hits, header=f"FOUND ({len(hits)})" if hits else "FOUND")

    def _existing_sources(self) -> set[str]:
        return {str(a.get("source") or "").rstrip("/").casefold() for a in service.overview()}

    def _render_results(self, hits: list[dict], header: str = "FOUND") -> None:
        self._clear_layout(self._found_lay)
        self._found_hdr.setText(header)
        existing = self._existing_sources()
        if not hits:
            empty = QLabel("No matching apps found. Try searching another keyword or use Advanced below.")
            empty.setWordWrap(True)
            empty.setFont(px_font(10))
            empty.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            self._found_lay.addWidget(empty)
            return

        for cand in hits:
            card = _card_frame()
            cl = QVBoxLayout(card)
            cl.setContentsMargins(12, 9, 12, 9)
            cl.setSpacing(4)

            top = QHBoxLayout()
            title = QLabel(str(cand.get("title") or "App"))
            title.setFont(hud_font(10, QFont.Weight.Bold))
            title.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
            top.addWidget(title)

            trust = cand.get("trust", "other")
            pub = str(cand.get("publisher") or "").strip()
            if trust == "official":
                b_txt = "OFFICIAL"
                b_col, b_bg = C.GREEN, "rgba(0, 80, 40, 110)"
            elif trust == "domain":
                b_txt = pub or "DOMAIN"
                b_col, b_bg = C.PRI, C.PRI_GHO
            else:
                b_txt = "COMMUNITY"
                b_col, b_bg = C.ACC2, "rgba(120, 75, 0, 100)"
            badge = QLabel(b_txt)
            badge.setFont(px_font(8, QFont.Weight.Bold))
            badge.setStyleSheet(
                f"color: {b_col}; background: {b_bg}; border: 1px solid {b_col}; "
                f"border-radius: 3px; padding: 1px 6px;"
            )
            top.addWidget(badge)
            top.addStretch()

            already = str(cand.get("source") or "").rstrip("/").casefold() in existing
            btn = QPushButton("ADDED" if already else "CHOOSE")
            btn.setFixedSize(84, 26)
            btn.setFont(hud_font(8, QFont.Weight.Bold))
            btn.setEnabled(not already)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(btn_css("dim" if already else "primary") + "QPushButton { padding: 0 4px; }")
            btn.clicked.connect(lambda _c=False, c=cand: self._open_setup(c))
            top.addWidget(btn)
            cl.addLayout(top)

            desc = QLabel(str(cand.get("summary") or ""))
            desc.setWordWrap(True)
            desc.setFont(px_font(10))
            desc.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
            cl.addWidget(desc)

            # Meta line (Internet vs Local runtime)
            meta_parts = []
            opts = cand.get("options") or []
            if opts:
                meta_parts.append(" · ".join(dict.fromkeys(o.get("label", o.get("kind", "")) for o in opts)))
            elif cand.get("kind") == "local":
                meta_parts.append(f"This computer ({cand.get('runtime', 'local')})")
            else:
                meta_parts.append("Internet")
            if trust == "other":
                meta_parts.append("Not published by the app itself — connect only if trusted")
            meta = QLabel("  •  ".join(p for p in meta_parts if p))
            meta.setWordWrap(True)
            meta.setFont(px_font(9))
            meta.setStyleSheet(
                f"color: {C.ACC2 if trust == 'other' else C.PRI_DIM}; background: transparent; border: none;"
            )
            cl.addWidget(meta)
            self._found_lay.addWidget(card)

    # ── Setup card when user picks a search result (auto-detects OAuth vs key vs open) ──
    def _open_setup(self, cand: dict) -> None:
        self._selected_cand = dict(cand)
        self._probe_meta = None
        self._clear_layout(self._setup_lay)

        hdr = QHBoxLayout()
        t_lbl = QLabel(f"CONNECT {str(cand.get('title') or 'APP').upper()}")
        t_lbl.setFont(hud_font(10, QFont.Weight.Bold))
        t_lbl.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        hdr.addWidget(t_lbl)
        self._auth_badge = QLabel("CHECKING AUTH…")
        self._auth_badge.setFont(px_font(8, QFont.Weight.Bold))
        self._auth_badge.setStyleSheet(
            f"color: {C.PRI_DIM}; background: transparent; border: 1px solid {C.BORDER}; "
            f"border-radius: 3px; padding: 1px 6px;"
        )
        hdr.addWidget(self._auth_badge)
        hdr.addStretch()
        cancel_b = QPushButton("CANCEL")
        cancel_b.setFixedSize(78, 24)
        cancel_b.setStyleSheet(btn_css("dim") + "QPushButton { padding: 0 6px; text-align: center; }")
        cancel_b.clicked.connect(self._setup_card.hide)
        hdr.addWidget(cancel_b)
        self._setup_lay.addLayout(hdr)

        opts = cand.get("options") or [{
            "label": "Internet" if cand.get("kind", "remote") == "remote" else f"This computer ({cand.get('runtime', '')})",
            "kind": cand.get("kind", "remote"),
            "source": cand.get("source", ""),
            "command": cand.get("command", ""),
            "args": cand.get("args", []),
            "runtime": cand.get("runtime", ""),
            "headers": cand.get("headers", {}),
        }]

        self._opt_box = QComboBox()
        self._opt_box.setStyleSheet(_COMBO_CSS)
        self._opt_box.setFixedHeight(30)
        for o in opts:
            rt = o.get("runtime")
            extra = ""
            if o.get("kind") == "local" and rt and not registry.runtime_available(rt):
                extra = f"  ({rt} not installed)"
            self._opt_box.addItem(f"{o.get('label', 'Connect')}{extra} — {o.get('source', '')[:48]}", o)
        if len(opts) > 1:
            ol = QLabel("Ways to connect:")
            ol.setFont(px_font(9))
            ol.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
            self._setup_lay.addWidget(ol)
        self._setup_lay.addWidget(self._opt_box)

        self._auth_note = QLabel(f"Checking how {cand.get('title', 'this app')} signs in…")
        self._auth_note.setWordWrap(True)
        self._auth_note.setFont(px_font(10))
        self._auth_note.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        self._setup_lay.addWidget(self._auth_note)

        # Collapsible optional token section (hidden by default for OAuth apps!)
        self._tok_toggle = QPushButton("▸  Use an API key / token instead (optional)")
        self._tok_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._tok_toggle.setFont(px_font(9))
        self._tok_toggle.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {C.TEXT_DIM}; border: none; text-align: left; padding: 2px 0; }}"
            f"QPushButton:hover {{ color: {C.PRI}; }}"
        )
        self._tok_toggle.hide()
        self._setup_lay.addWidget(self._tok_toggle)

        self._tok_wrap = QWidget()
        self._tok_wrap.setStyleSheet("background: transparent; border: none;")
        twl = QVBoxLayout(self._tok_wrap)
        twl.setContentsMargins(0, 0, 0, 0)
        twl.setSpacing(4)
        self._tok_lbl = QLabel("API key or bearer token:")
        self._tok_lbl.setFont(px_font(9))
        self._tok_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        twl.addWidget(self._tok_lbl)
        self._tok_in = QLineEdit()
        self._tok_in.setEchoMode(QLineEdit.EchoMode.Password)
        self._tok_in.setPlaceholderText("Paste API key or bearer token")
        self._tok_in.setFixedHeight(32)
        self._tok_in.setStyleSheet(_INPUT_CSS)
        twl.addWidget(self._tok_in)
        self._tok_wrap.hide()
        self._setup_lay.addWidget(self._tok_wrap)

        def _toggle_tok() -> None:
            show = not self._tok_wrap.isVisible()
            self._tok_wrap.setVisible(show)
            self._tok_toggle.setText(
                ("▾  " if show else "▸  ") + "Use an API key / token instead (optional)"
            )
            if self._auth_mode == "oauth":
                self._conn_btn.setText("ADD && CONNECT" if show and self._tok_in.text().strip() else "SIGN IN && CONNECT")

        self._tok_toggle.clicked.connect(_toggle_tok)
        self._tok_in.textChanged.connect(lambda txt: (
            self._conn_btn.setText("ADD && CONNECT" if txt.strip() else "SIGN IN && CONNECT")
            if self._auth_mode == "oauth" else None
        ))

        self._conn_btn = QPushButton("CHECKING…")
        self._conn_btn.setFixedHeight(32)
        self._conn_btn.setEnabled(False)
        self._conn_btn.setFont(hud_font(9, QFont.Weight.Bold))
        self._conn_btn.setStyleSheet(btn_css("primary"))
        self._conn_btn.clicked.connect(self._submit_setup)
        self._setup_lay.addWidget(self._conn_btn)

        self._auth_mode = "checking"
        self._opt_box.currentIndexChanged.connect(lambda _i: self._start_probe())
        self._setup_card.show()
        self._start_probe()

    def _start_probe(self) -> None:
        if not self._selected_cand:
            return
        o = self._opt_box.currentData() or {}
        merged = dict(self._selected_cand)
        merged.update({k: v for k, v in o.items() if k != "label"})
        self._probe_seq += 1
        seq = self._probe_seq
        self._auth_mode = "checking"
        self._conn_btn.setEnabled(False)
        self._conn_btn.setText("CHECKING…")
        self._auth_badge.setText("CHECKING AUTH…")
        self._tok_wrap.hide()
        self._tok_toggle.hide()

        def _work() -> None:
            info = service.probe(merged)
            self._probe_done.emit(seq, info)

        threading.Thread(target=_work, name="mcp-probe", daemon=True).start()

    def _on_probe_done(self, seq: int, info: dict) -> None:
        if seq != self._probe_seq:
            return
        mode = str(info.get("mode") or "unknown")
        self._auth_mode = mode
        self._probe_meta = info.get("meta")
        self._conn_btn.setEnabled(True)

        def _set_badge(text: str, col: str) -> None:
            self._auth_badge.setText(text)
            self._auth_badge.setStyleSheet(
                f"color: {col}; background: transparent; border: 1px solid {col}; "
                f"border-radius: 3px; padding: 1px 6px;"
            )

        if mode == "oauth":
            if info.get("supports_register"):
                _set_badge("BROWSER SIGN-IN", C.GREEN)
                self._auth_note.setText(
                    "No API key needed. Press Sign In & Connect to authenticate in your browser."
                )
                self._auth_note.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
                self._conn_btn.setText("SIGN IN && CONNECT")
                self._tok_toggle.show()
                self._tok_wrap.hide()
            else:
                _set_badge("OAUTH / KEY", C.ACC2)
                self._auth_note.setText(
                    "This server uses OAuth without automatic client registration. "
                    "You can try browser sign-in or paste an API key / token below."
                )
                self._auth_note.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
                self._conn_btn.setText("ADD && CONNECT")
                self._tok_wrap.show()
        elif mode == "none":
            _set_badge("NO SIGN-IN NEEDED", C.GREEN)
            self._auth_note.setText("Connects directly — no API key or login required.")
            self._auth_note.setStyleSheet(f"color: {C.GREEN}; background: transparent; border: none;")
            self._conn_btn.setText("ADD && CONNECT")
        elif mode == "local":
            rt = info.get("runtime") or "program"
            if not registry.runtime_available(rt):
                _set_badge(f"NEEDS {rt.upper()}", "#ff7777")
                self._auth_note.setText(f"Needs {rt}, which is not installed on this computer.")
                self._auth_note.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
            else:
                _set_badge(f"LOCAL ({rt.upper()})", C.PRI)
                self._auth_note.setText(
                    f"Runs locally with {rt}. No API key needed here. Connect only if you trust its maker."
                )
                self._auth_note.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
            self._conn_btn.setText("ADD && CONNECT")
        elif mode == "key":
            _set_badge("API KEY REQUIRED", C.ACC2)
            self._auth_note.setText(
                info.get("detail") or "This server requires an API key or bearer token."
            )
            self._auth_note.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
            self._tok_wrap.show()
            self._conn_btn.setText("ADD && CONNECT")
        else:
            _set_badge("AUTH UNKNOWN", C.TEXT_DIM)
            self._auth_note.setText(
                f"Could not check sign-in method right now ({info.get('detail', 'unreachable')}). "
                "Add it now, or supply an optional token below."
            )
            self._auth_note.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
            self._tok_toggle.show()
            self._conn_btn.setText("ADD && CONNECT")

    def _submit_setup(self) -> None:
        if not self._selected_cand:
            return
        o = self._opt_box.currentData() or {}
        merged = dict(self._selected_cand)
        merged.update({k: v for k, v in o.items() if k != "label"})
        tok = self._tok_in.text().strip()
        use_oauth = (self._auth_mode == "oauth" and not tok)
        added = service.add(merged, token=tok, auth_mode="oauth" if use_oauth else self._auth_mode)
        self._setup_card.hide()
        self._refresh_yours()
        if use_oauth:
            self._set_msg(
                f"Opening your browser to sign in to {added['title']}… waiting for approval.",
                C.PRI,
            )
            self._signin_async(added["key"], self._probe_meta)
        else:
            self._set_msg(f"Connecting to {added['title']}…", C.PRI_DIM)
            self._connect_async(added["key"])

    def _signin_async(self, key: str, meta: dict | None = None) -> None:
        def _work() -> None:
            res = service.sign_in_and_connect(key, meta=meta)
            self._connect_done.emit(key, res)
        threading.Thread(target=_work, name=f"mcp-oauth-{key[:10]}", daemon=True).start()

    def _connect_async(self, key: str) -> None:
        def _work() -> None:
            res = service.connect(key)
            self._connect_done.emit(key, res)
        threading.Thread(target=_work, name=f"mcp-conn-{key[:10]}", daemon=True).start()

    def _on_connect_done(self, key: str, res: dict) -> None:
        if res.get("ok"):
            self._set_msg(f"Connected: {res.get('actions', 0)} actions ready.", C.GREEN)
        elif res.get("state") == "signin":
            detail = str(res.get("error") or "This app wants you to sign in.")
            self._set_msg(f"Sign-in needed: {detail}", C.ACC2)
        else:
            self._set_msg(f"Saved, not connected yet: {res.get('error', 'unreachable')}", C.ACC2)
        self._refresh_yours()

    # ── YOUR APPS list ──
    def _refresh_yours(self) -> None:
        self._clear_layout(self._yours_lay)
        apps = service.overview()
        if not apps:
            lbl = QLabel("No app is connected yet. Search for one above.")
            lbl.setWordWrap(True)
            lbl.setFont(px_font(10))
            lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
            self._yours_lay.addWidget(lbl)
            return

        for a in apps:
            card = _card_frame("rgba(0, 14, 22, 185)")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(12, 8, 12, 8)
            cl.setSpacing(4)

            row = QHBoxLayout()
            title = QLabel(str(a["title"]))
            title.setFont(hud_font(10, QFont.Weight.Bold))
            title.setStyleSheet(f"color: {C.TEXT}; background: transparent; border: none;")
            row.addWidget(title)

            st = a.get("state", "new")
            if st == "connected":
                st_txt, st_col = f"Connected · {a['actions']} actions", C.GREEN
            elif st == "signin":
                st_txt, st_col = "Sign in again", C.ACC2
            elif st == "error":
                st_txt, st_col = f"Not working", "#ff7777"
            elif not a.get("enabled", True):
                st_txt, st_col = "Off", C.TEXT_DIM
            else:
                st_txt, st_col = "Not connected yet", C.PRI_DIM

            pill = QLabel(st_txt)
            pill.setFont(px_font(9))
            pill.setStyleSheet(f"color: {st_col}; background: transparent; border: none;")
            row.addWidget(pill)
            row.addStretch()

            if st != "connected":
                cb = QPushButton("SIGN IN" if st == "signin" else "CONNECT")
                cb.setFixedSize(90, 26)
                cb.setStyleSheet(btn_css("primary") + "QPushButton { padding: 0 6px; text-align: center; }")
                if st == "signin" and a.get("auth_mode") in ("oauth", ""):
                    cb.clicked.connect(lambda _c=False, k=a["key"], t=a["title"]: (
                        self._set_msg(f"Opening browser to sign in to {t}…", C.PRI),
                        self._signin_async(k),
                    ))
                else:
                    cb.clicked.connect(lambda _c=False, k=a["key"]: (
                        self._set_msg("Connecting…", C.PRI_DIM),
                        self._connect_async(k),
                    ))
                row.addWidget(cb)

            rm = QPushButton("REMOVE")
            rm.setFixedSize(82, 26)
            rm.setStyleSheet(btn_css("dim") + "QPushButton { padding: 0 6px; text-align: center; }")
            rm.clicked.connect(lambda _c=False, k=a["key"]: self._ask_remove(k))
            row.addWidget(rm)
            cl.addLayout(row)

            if st == "error" and a.get("error"):
                el = QLabel(str(a["error"])[:140])
                el.setWordWrap(True)
                el.setFont(px_font(9))
                el.setStyleSheet(f"color: #ff9999; background: transparent; border: none;")
                cl.addWidget(el)

            # Two-step inline confirm bar
            if self._confirm_remove == a["key"]:
                wrow = QHBoxLayout()
                wlbl = QLabel(f"Remove {a['title']}? Its sign-in on this computer is deleted too.")
                wlbl.setWordWrap(True)
                wlbl.setFont(px_font(9))
                wlbl.setStyleSheet(f"color: {C.ACC2}; background: transparent; border: none;")
                wrow.addWidget(wlbl, 1)
                yes = QPushButton("YES, REMOVE")
                yes.setFixedSize(108, 26)
                yes.setStyleSheet(
                    "QPushButton { background: rgba(180,30,30,0.3); color: #ff8888; "
                    "border: 1px solid #ff5555; border-radius: 3px; padding: 0 6px; }"
                )
                yes.clicked.connect(lambda _c=False, k=a["key"]: self._do_remove(k))
                wrow.addWidget(yes)
                no = QPushButton("CANCEL")
                no.setFixedSize(76, 26)
                no.setStyleSheet(btn_css("dim") + "QPushButton { padding: 0 6px; text-align: center; }")
                no.clicked.connect(lambda _c=False: self._ask_remove(""))
                wrow.addWidget(no)
                cl.addLayout(wrow)

            self._yours_lay.addWidget(card)

    def _ask_remove(self, key: str) -> None:
        self._confirm_remove = key
        self._refresh_yours()

    def _do_remove(self, key: str) -> None:
        service.remove(key)
        self._confirm_remove = ""
        self._set_msg("App removed.", C.TEXT_DIM)
        self._refresh_yours()

    # ── Advanced URL / JSON import ──
    def _add_link(self) -> None:
        url = self._link_in.text().strip()
        if not url.startswith("https://"):
            self._set_msg("That link cannot be connected. It must start with https://.", "#ff8888")
            return
        hits = registry.search_curated(url)
        self._link_in.clear()
        if hits:
            self._open_setup(hits[0])

    def _import_json(self) -> None:
        raw = self._json_in.toPlainText().strip()
        if not raw:
            return
        try:
            added = service.add_from_json(raw)
            self._set_msg(f"Imported {len(added)} MCP server(s).", C.GREEN)
            self._json_in.clear()
            self._refresh_yours()
        except Exception as e:
            self._set_msg(f"Invalid JSON: {e}", "#ff8888")
