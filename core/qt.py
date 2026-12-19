"""core/qt.py — minimal PyQt6 namespace shim for plugins that import core.qt."""
from PyQt6 import QtCore, QtGui, QtWidgets

__all__ = ["QtCore", "QtGui", "QtWidgets"]
