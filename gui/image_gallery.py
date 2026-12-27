"""gui/image_gallery.py — Multi-image HUD gallery & single-image focus viewer.

Displays local disk images and web/browser image URLs in a responsive grid
inside the centre of the HUD (4, 6, 9+ thumbnails visible at once). Clicking
any thumbnail (or calling select_image) opens that image alone in full-surface
focus mode, with Gallery / Prev / Next / Open / Close controls.

Web URLs are downloaded on background daemon threads with strict timeout, size
and content-type checks so the Qt main thread never stalls.
"""
from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import threading
import webbrowser
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QFont, QKeyEvent, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from gui.style import hud_font, mono_font
from gui.theme import C

_MAX_DOWNLOAD_BYTES = 15 * 1024 * 1024
_DOWNLOAD_TIMEOUT = 10.0
_THUMB_W = 196
_THUMB_H = 128

_MAGIC_EXT = (
    (b"\x89PNG\r\n\x1a\n", ".png"),
    (b"\xff\xd8\xff", ".jpg"),
    (b"GIF87a", ".gif"),
    (b"GIF89a", ".gif"),
    (b"BM", ".bmp"),
)


def _is_url(src: str) -> bool:
    s = (src or "").strip().lower()
    return s.startswith("http://") or s.startswith("https://")


def _cache_dir() -> Path:
    try:
        from core.paths import data_dir
        d = data_dir() / "image_cache"
    except Exception:
        d = Path(__file__).resolve().parent.parent / "logs" / "image_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _sniff_ext(head: bytes, content_type: str, url: str) -> str:
    for magic, ext in _MAGIC_EXT:
        if head.startswith(magic):
            return ext
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ".webp"
    ct = (content_type or "").lower()
    for token, ext in (
        ("png", ".png"),
        ("jpeg", ".jpg"),
        ("jpg", ".jpg"),
        ("webp", ".webp"),
        ("gif", ".gif"),
        ("bmp", ".bmp"),
        ("svg", ".svg"),
    ):
        if token in ct:
            return ext
    low = url.split("?", 1)[0].lower()
    for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg"):
        if low.endswith(ext):
            return ext
    return ""


def _download_image(url: str) -> tuple[str, str]:
    """Download an image URL safely to image_cache/. Returns (local_path, err)."""
    try:
        import requests
    except Exception as exc:
        return "", f"requests unavailable: {exc}"

    cache = _cache_dir()
    digest = hashlib.sha256(url.encode("utf-8", errors="ignore")).hexdigest()[:20]
    for existing in cache.glob(f"{digest}.*"):
        if existing.is_file() and existing.stat().st_size > 128:
            return str(existing), ""

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
        ),
        "Accept": "image/avif,image/webp,image/png,image/jpeg,image/*,*/*;q=0.8",
    }
    try:
        resp = requests.get(url, headers=headers, stream=True, timeout=_DOWNLOAD_TIMEOUT)
    except Exception as exc:
        return "", f"download failed: {exc}"

    try:
        if resp.status_code != 200:
            return "", f"HTTP {resp.status_code}"
        ctype = resp.headers.get("Content-Type", "")
        chunks: list[bytes] = []
        total = 0
        for chunk in resp.iter_content(chunk_size=32768):
            if not chunk:
                continue
            total += len(chunk)
            if total > _MAX_DOWNLOAD_BYTES:
                return "", "image exceeds 15 MB limit"
            chunks.append(chunk)
        data = b"".join(chunks)
        if len(data) < 64:
            return "", "empty image"
        ext = _sniff_ext(data[:16], ctype, url)
        if not ext and not ctype.lower().startswith("image/"):
            return "", f"not an image ({ctype or 'unknown'})"
        ext = ext or ".img"
        out = cache / f"{digest}{ext}"
        tmp = cache / f"{digest}{ext}.tmp"
        tmp.write_bytes(data)
        tmp.replace(out)
        return str(out), ""
    finally:
        try:
            resp.close()
        except Exception:
            pass


def normalize_item(raw: Any, index: int) -> dict[str, str]:
    """Convert a string path/URL or dict into a normalized image descriptor."""
    if isinstance(raw, str):
        src = raw.strip()
        origin = "WEB" if _is_url(src) else "DISK"
        name = src.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        return {
            "source": src,
            "local_path": "" if _is_url(src) else src,
            "title": (name or f"Image {index + 1}")[:64],
            "caption": "",
            "origin": origin,
            "page_url": "",
        }
    d = dict(raw or {})
    src = str(d.get("source") or d.get("url") or d.get("path") or "").strip()
    local = str(d.get("local_path") or ("" if _is_url(src) else src)).strip()
    origin = str(d.get("origin") or ("WEB" if _is_url(src) else "DISK")).upper()[:8]
    fallback_name = src.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    title = str(d.get("title") or fallback_name or f"Image {index + 1}").strip()[:64]
    return {
        "source": src,
        "local_path": local,
        "title": title,
        "caption": str(d.get("caption") or "").strip()[:140],
        "origin": origin,
        "page_url": str(d.get("page_url") or "").strip(),
    }


def _hud_btn(text: str, accent: bool = False) -> QPushButton:
    b = QPushButton(text)
    b.setFont(hud_font(8, QFont.Weight.Bold))
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    fg = C.PRI if accent else C.TEXT_DIM
    border = C.BORDER_B if accent else C.BORDER
    b.setStyleSheet(f"""
        QPushButton {{
            color: {fg};
            background: transparent;
            border: 1px solid {border};
            border-radius: 3px;
            padding: 2px 8px;
        }}
        QPushButton:hover {{
            color: {C.WHITE};
            border-color: {C.PRI};
            background: {C.PRI_GHO};
        }}
        QPushButton:disabled {{
            color: {C.BORDER_B};
            border-color: {C.BORDER};
        }}
    """)
    return b


def _clear_layout(layout) -> None:
    while layout.count():
        it = layout.takeAt(0)
        w = it.widget()
        if w is not None:
            w.hide()
            w.setParent(None)
            w.deleteLater()


class _ThumbCard(QFrame):
    """Clickable thumbnail card for one image inside the HUD gallery grid."""

    clicked = pyqtSignal(int)

    def __init__(self, index: int, item: dict[str, str], parent=None):
        super().__init__(parent)
        self.index = index
        self.setObjectName("HudCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setStyleSheet(f"""
            QFrame#HudCard {{
                background: {C.PANEL2};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
            }}
            QFrame#HudCard:hover {{
                border: 1px solid {C.PRI};
                background: {C.PRI_GHO};
            }}
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(4)

        # Top badge row: #index  +  DISK/WEB tag
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        idx_lbl = QLabel(f"#{index + 1}")
        idx_lbl.setFont(mono_font(8, QFont.Weight.Bold))
        idx_lbl.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        top.addWidget(idx_lbl)
        top.addStretch(1)

        origin_col = C.AMB if item["origin"] == "WEB" else C.GREEN
        tag = QLabel(item["origin"])
        tag.setFont(mono_font(7, QFont.Weight.Bold))
        tag.setStyleSheet(f"color: {origin_col}; background: transparent; border: none;")
        top.addWidget(tag)
        lay.addLayout(top)

        # Image preview box
        self._img_lbl = QLabel("LOADING…" if not item["local_path"] else "…")
        self._img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._img_lbl.setFixedHeight(_THUMB_H)
        self._img_lbl.setFont(mono_font(8))
        self._img_lbl.setStyleSheet(
            f"color: {C.TEXT_DIM}; background: {C.BG}; border: none; border-radius: 2px;"
        )
        self._img_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        lay.addWidget(self._img_lbl)

        # Title
        title = QLabel(item["title"] or f"Image {index + 1}")
        title.setFont(hud_font(8, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {C.WHITE}; background: transparent; border: none;")
        title.setWordWrap(False)
        title.setToolTip(item["caption"] or item["source"])
        lay.addWidget(title)

    def set_pixmap(self, pm: QPixmap) -> None:
        if pm.isNull():
            self.set_error("UNREADABLE")
            return
        scaled = pm.scaled(
            QSize(_THUMB_W, _THUMB_H),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._img_lbl.setText("")
        self._img_lbl.setPixmap(scaled)

    def set_error(self, msg: str) -> None:
        self._img_lbl.setPixmap(QPixmap())
        self._img_lbl.setText((msg or "FAILED")[:22].upper())

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.index)
        super().mousePressEvent(event)


class ImageGalleryWidget(QWidget):
    """Multi-image HUD gallery with one-click full-surface focus mode."""

    close_requested = pyqtSignal()
    _loaded_sig = pyqtSignal(int, int, str, str)  # (generation, index, local_path, error)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list[dict[str, str]] = []
        self._pixmaps: dict[int, QPixmap] = {}
        self._errors: dict[int, str] = {}
        self._cards: dict[int, _ThumbCard] = {}
        self._selected: int | None = None
        self._title: str = "IMAGES"
        self._gen: int = 0
        self._cols: int = 3
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setStyleSheet(f"background: {C.BG};")

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 4)
        root.setSpacing(6)

        # Header bar
        hdr = QHBoxLayout()
        hdr.setSpacing(6)
        self._hdr_title = QLabel("◧  IMAGES")
        self._hdr_title.setFont(hud_font(9, QFont.Weight.Bold))
        self._hdr_title.setStyleSheet(f"color: {C.PRI}; background: transparent; border: none;")
        hdr.addWidget(self._hdr_title)

        self._count_lbl = QLabel("")
        self._count_lbl.setFont(mono_font(8))
        self._count_lbl.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent; border: none;")
        hdr.addWidget(self._count_lbl)
        hdr.addStretch(1)

        self._back_btn = _hud_btn("← GALLERY", accent=True)
        self._back_btn.clicked.connect(self.show_gallery)
        hdr.addWidget(self._back_btn)

        self._prev_btn = _hud_btn("‹ PREV")
        self._prev_btn.clicked.connect(lambda: self._step(-1))
        hdr.addWidget(self._prev_btn)

        self._next_btn = _hud_btn("NEXT ›")
        self._next_btn.clicked.connect(lambda: self._step(1))
        hdr.addWidget(self._next_btn)

        self._open_btn = _hud_btn("OPEN")
        self._open_btn.clicked.connect(self._open_external)
        hdr.addWidget(self._open_btn)

        self._close_btn = _hud_btn("✕ CLOSE")
        self._close_btn.clicked.connect(self.close_requested.emit)
        hdr.addWidget(self._close_btn)
        root.addLayout(hdr)

        # Inner stack: 0 = grid gallery, 1 = single-image focus view
        self._stack = QStackedWidget()

        # Page 0: scrollable multi-image grid
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scroll.setStyleSheet(f"""
            QScrollArea {{ background: {C.BG}; border: none; }}
            QScrollBar:vertical {{
                background: {C.BG}; width: 6px; margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {C.BORDER_B}; border-radius: 3px; min-height: 24px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
        """)
        self._grid_host = QWidget()
        self._grid_host.setStyleSheet(f"background: {C.BG};")
        self._grid = QGridLayout(self._grid_host)
        self._grid.setContentsMargins(2, 2, 2, 2)
        self._grid.setSpacing(8)
        self._scroll.setWidget(self._grid_host)
        self._stack.addWidget(self._scroll)

        # Page 1: single-image focus view
        focus_page = QWidget()
        focus_page.setStyleSheet(f"background: {C.BG};")
        fv = QVBoxLayout(focus_page)
        fv.setContentsMargins(2, 2, 2, 2)
        fv.setSpacing(4)

        self._focus_img = QLabel("")
        self._focus_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._focus_img.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._focus_img.setStyleSheet(
            f"color: {C.TEXT_DIM}; background: #000000; border: 1px solid {C.BORDER}; border-radius: 4px;"
        )
        fv.addWidget(self._focus_img, stretch=1)

        self._focus_cap = QLabel("")
        self._focus_cap.setFont(mono_font(8))
        self._focus_cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._focus_cap.setStyleSheet(f"color: {C.TEXT_MED}; background: transparent; border: none;")
        self._focus_cap.setWordWrap(True)
        fv.addWidget(self._focus_cap)
        self._stack.addWidget(focus_page)

        root.addWidget(self._stack, stretch=1)
        self._loaded_sig.connect(self._on_loaded)
        self._sync_controls()

    # ── Public API (called on Qt main thread) ───────────────────────────────
    def set_images(self, items: list[Any], title: str = "", selected: int | None = None) -> None:
        self._gen += 1
        gen = self._gen
        self._items = [normalize_item(it, i) for i, it in enumerate(items or []) if it]
        self._pixmaps.clear()
        self._errors.clear()
        self._cards.clear()
        self._title = (title or "IMAGES").strip()[:48]
        self._selected = None

        self._rebuild_grid()

        # Kick off loading local files immediately and web URLs in background threads
        for idx, item in enumerate(self._items):
            if item["local_path"]:
                self._load_local(gen, idx, item["local_path"])
            elif _is_url(item["source"]):
                threading.Thread(
                    target=self._fetch_worker,
                    args=(gen, idx, item["source"]),
                    daemon=True,
                    name=f"hud-img-{gen}-{idx}",
                ).start()
            else:
                self._on_loaded(gen, idx, "", "missing path")

        if selected is not None and 0 <= int(selected) < len(self._items):
            self.select_index(int(selected))
        elif len(self._items) == 1 and selected is None:
            self.select_index(0)
        else:
            self.show_gallery()

    def select_index(self, index: int) -> bool:
        if not (0 <= index < len(self._items)):
            return False
        self._selected = index
        self._stack.setCurrentIndex(1)
        self._render_focus()
        self._sync_controls()
        return True

    def select_target(self, target: Any) -> bool:
        """Select by 0-based int, 1-based str number, title substring, or None/-1/'all' for gallery."""
        if target is None or target == -1 or str(target).strip().lower() in ("all", "gallery", "grid"):
            self.show_gallery()
            return True
        if isinstance(target, int):
            return self.select_index(target)
        s = str(target).strip()
        if s.isdigit():
            # Accept 1-based index when passed as string from voice/tool layers
            n = int(s)
            if 1 <= n <= len(self._items):
                return self.select_index(n - 1)
            return self.select_index(n)
        low = s.lower()
        for i, item in enumerate(self._items):
            if low in item["title"].lower() or low in item["caption"].lower():
                return self.select_index(i)
        return False

    def show_gallery(self) -> None:
        self._selected = None
        self._stack.setCurrentIndex(0)
        self._sync_controls()

    def clear(self) -> None:
        self._gen += 1
        self._items.clear()
        self._pixmaps.clear()
        self._errors.clear()
        self._cards.clear()
        self._selected = None
        _clear_layout(self._grid)
        self._focus_img.setPixmap(QPixmap())
        self._focus_img.setText("")
        self._focus_cap.setText("")
        self._sync_controls()

    def state(self) -> dict[str, Any]:
        return {
            "count": len(self._items),
            "mode": "focus" if self._selected is not None else "gallery",
            "selected": (self._selected + 1) if self._selected is not None else None,
            "title": self._title,
        }

    # ── Loading ─────────────────────────────────────────────────────────────
    def _fetch_worker(self, gen: int, idx: int, url: str) -> None:
        path, err = _download_image(url)
        self._loaded_sig.emit(gen, idx, path, err)

    def _load_local(self, gen: int, idx: int, path: str) -> None:
        if not path or not Path(path).exists():
            self._on_loaded(gen, idx, "", "not found")
            return
        self._on_loaded(gen, idx, path, "")

    def _on_loaded(self, gen: int, idx: int, local_path: str, error: str) -> None:
        if gen != self._gen or not (0 <= idx < len(self._items)):
            return
        if error or not local_path:
            self._errors[idx] = error or "failed"
            card = self._cards.get(idx)
            if card is not None:
                card.set_error(self._errors[idx])
        else:
            pm = QPixmap(local_path)
            if pm.isNull():
                self._errors[idx] = "unsupported"
                card = self._cards.get(idx)
                if card is not None:
                    card.set_error("unsupported")
            else:
                self._items[idx]["local_path"] = local_path
                self._pixmaps[idx] = pm
                card = self._cards.get(idx)
                if card is not None:
                    card.set_pixmap(pm)
        if self._selected == idx:
            self._render_focus()

    # ── Layout & Rendering ──────────────────────────────────────────────────
    def _compute_cols(self) -> int:
        w = max(self.width(), 480)
        if w >= 780:
            return 4
        if w >= 480:
            return 3
        return 2

    def _rebuild_grid(self) -> None:
        _clear_layout(self._grid)
        self._cards.clear()
        cols = self._compute_cols()
        self._cols = cols
        for idx, item in enumerate(self._items):
            card = _ThumbCard(idx, item, self._grid_host)
            card.clicked.connect(self.select_index)
            if idx in self._pixmaps:
                card.set_pixmap(self._pixmaps[idx])
            elif idx in self._errors:
                card.set_error(self._errors[idx])
            self._cards[idx] = card
            self._grid.addWidget(card, idx // cols, idx % cols)
        for c in range(cols):
            self._grid.setColumnStretch(c, 1)

    def _render_focus(self) -> None:
        if self._selected is None or not (0 <= self._selected < len(self._items)):
            return
        idx = self._selected
        item = self._items[idx]
        pm = self._pixmaps.get(idx)
        if pm is not None and not pm.isNull():
            avail = self._focus_img.size()
            tw = max(120, avail.width() - 12)
            th = max(120, avail.height() - 12)
            if pm.width() * 2 < tw and pm.height() * 2 < th:
                tw, th = pm.width() * 2, pm.height() * 2
            scaled = pm.scaled(
                QSize(tw, th),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._focus_img.setText("")
            self._focus_img.setPixmap(scaled)
        elif idx in self._errors:
            self._focus_img.setPixmap(QPixmap())
            self._focus_img.setText(f"Could not display image: {self._errors[idx]}")
        else:
            self._focus_img.setPixmap(QPixmap())
            self._focus_img.setText("Loading image…")

        cap_parts = [f"#{idx + 1} / {len(self._items)}", item["origin"], item["title"]]
        if item["caption"] and item["caption"] != item["title"]:
            cap_parts.append(item["caption"])
        self._focus_cap.setText("  ·  ".join(p for p in cap_parts if p))

    def _sync_controls(self) -> None:
        n = len(self._items)
        in_focus = self._selected is not None and 0 <= self._selected < n
        if in_focus:
            it = self._items[self._selected]
            self._hdr_title.setText(f"◧  {it['title'][:36]}")
            self._count_lbl.setText(f"#{self._selected + 1} / {n}")
        else:
            self._hdr_title.setText(f"◧  {self._title[:36]}")
            self._count_lbl.setText(f"{n} IMAGE{'S' if n != 1 else ''}" if n else "")

        self._back_btn.setVisible(in_focus and n > 1)
        self._prev_btn.setVisible(in_focus and n > 1)
        self._next_btn.setVisible(in_focus and n > 1)
        self._open_btn.setVisible(in_focus)

    def _step(self, delta: int) -> None:
        if not self._items:
            return
        cur = 0 if self._selected is None else self._selected
        self.select_index((cur + delta) % len(self._items))

    def _open_external(self) -> None:
        if self._selected is None or not (0 <= self._selected < len(self._items)):
            return
        item = self._items[self._selected]
        target = item["page_url"] or item["source"] or item["local_path"]
        if not target:
            return
        try:
            if _is_url(target):
                webbrowser.open(target)
            elif Path(target).exists():
                if platform.system() == "Windows":
                    os.startfile(target)  # noqa: S606
                elif platform.system() == "Darwin":
                    subprocess.Popen(["open", target])
                else:
                    subprocess.Popen(["xdg-open", target])
        except Exception:
            pass

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._selected is not None:
            self._render_focus()
        elif self._items and self._compute_cols() != self._cols:
            self._rebuild_grid()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        if key == Qt.Key.Key_Escape:
            if self._selected is not None and len(self._items) > 1:
                self.show_gallery()
            else:
                self.close_requested.emit()
            return
        if self._selected is not None:
            if key == Qt.Key.Key_Left:
                self._step(-1)
                return
            if key == Qt.Key.Key_Right:
                self._step(1)
                return
        super().keyPressEvent(event)
