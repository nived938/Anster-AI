"""gui/suggestions.py — compact clickable prompt chips bar helper."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QWidget

from core import suggest
from gui.style import px_font
from gui.theme import C


class SuggestionsBar(QWidget):
    chosen = pyqtSignal(str)

    def __init__(self, enabled_plugins: set[str] | None = None, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(0, 2, 0, 2)
        self._lay.setSpacing(6)
        self.refresh(enabled_plugins)

    def refresh(self, enabled_plugins: set[str] | None = None) -> None:
        while self._lay.count():
            item = self._lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        for text in suggest.suggestions(enabled_plugins, limit=4):
            btn = QPushButton(text)
            btn.setFont(px_font(10))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(
                f"QPushButton {{ background: transparent; color: {C.TEXT_DIM}; "
                f"border: 1px solid {C.BORDER}; border-radius: 3px; padding: 3px 8px; }}"
                f"QPushButton:hover {{ color: {C.PRI}; border-color: {C.PRI}; }}"
            )
            btn.clicked.connect(lambda _c=False, s=text: self.chosen.emit(s))
            self._lay.addWidget(btn)
        self._lay.addStretch()
