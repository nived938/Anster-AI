"""core/brave.py — finds a local Chromium / Brave / Edge / Chrome executable."""
from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path


def find_browser() -> str | None:
    os_name = platform.system()
    if os_name == "Windows":
        candidates = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "BraveSoftware/Brave-Browser/Application/brave.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "BraveSoftware/Brave-Browser/Application/brave.exe",
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
        ]
        for p in candidates:
            if p.is_file():
                return str(p)
    for name in ("brave-browser", "brave", "google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        hit = shutil.which(name)
        if hit:
            return hit
    return None
