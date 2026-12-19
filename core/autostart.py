"""core/autostart.py — cross-platform start-at-login toggle for JARVIS."""
from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

from core.paths import APP_ID, data_dir

_OS = platform.system()
_WIN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_VALUE_NAME = f"{APP_ID}Assistant"


def launch_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    main_py = data_dir() / "main.py"
    py = sys.executable
    if _OS == "Windows" and py.lower().endswith("python.exe"):
        pyw = py[:-10] + "pythonw.exe"
        if os.path.isfile(pyw):
            py = pyw
    return f'"{py}" "{main_py}"'


def _linux_file() -> Path:
    return Path.home() / ".config" / "autostart" / f"{APP_ID.lower()}.desktop"


def _mac_file() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"com.{APP_ID.lower()}.assistant.plist"


def is_enabled() -> bool:
    if _OS == "Windows":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _WIN_KEY, 0, winreg.KEY_READ) as k:
                val, _ = winreg.QueryValueEx(k, _VALUE_NAME)
                return bool(str(val or "").strip())
        except OSError:
            return False
    if _OS == "Darwin":
        return _mac_file().is_file()
    return _linux_file().is_file()


def set_enabled(on: bool) -> tuple[bool, str]:
    try:
        if _OS == "Windows":
            import winreg
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _WIN_KEY) as k:
                if on:
                    winreg.SetValueEx(k, _VALUE_NAME, 0, winreg.REG_SZ, launch_command())
                else:
                    try:
                        winreg.DeleteValue(k, _VALUE_NAME)
                    except FileNotFoundError:
                        pass
            return True, "enabled" if on else "disabled"
        if _OS == "Darwin":
            p = _mac_file()
            if on:
                p.parent.mkdir(parents=True, exist_ok=True)
                args = [sys.executable, str(data_dir() / "main.py")] if not getattr(sys, "frozen", False) else [sys.executable]
                items = "\n".join(f"    <string>{a}</string>" for a in args)
                p.write_text(
                    '<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
                    '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
                    '<plist version="1.0"><dict>\n'
                    f'  <key>Label</key><string>com.{APP_ID.lower()}.assistant</string>\n'
                    f'  <key>ProgramArguments</key><array>\n{items}\n  </array>\n'
                    '  <key>RunAtLoad</key><true/>\n'
                    '</dict></plist>\n',
                    encoding="utf-8",
                )
            elif p.exists():
                p.unlink()
            return True, "enabled" if on else "disabled"
        p = _linux_file()
        if on:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(
                "[Desktop Entry]\n"
                "Type=Application\n"
                f"Name={APP_ID}\n"
                f"Exec={launch_command()}\n"
                "X-GNOME-Autostart-enabled=true\n",
                encoding="utf-8",
            )
        elif p.exists():
            p.unlink()
        return True, "enabled" if on else "disabled"
    except Exception as e:
        return False, str(e)
