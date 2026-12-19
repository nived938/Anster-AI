"""core/notify.py — cross-platform desktop toast notification wrapper."""
from __future__ import annotations

import platform
import subprocess
import threading

_OS = platform.system()


def send(title: str, message: str, duration: int = 6) -> bool:
    """Fire a non-blocking desktop notification. Never raises."""
    title = str(title or "JARVIS")[:80]
    message = str(message or "")[:240]

    def _run() -> None:
        if _OS == "Windows":
            try:
                from win10toast import ToastNotifier
                ToastNotifier().show_toast(title, message, duration=duration, threaded=False)
                return
            except Exception:
                pass
            try:
                ps_title = title.replace("'", "''")
                ps_msg = message.replace("'", "''")
                script = (
                    "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
                    "ContentType = WindowsRuntime] > $null; "
                    "$t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
                    "[Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
                    f"$t.GetElementsByTagName('text')[0].AppendChild($t.CreateTextNode('{ps_title}')) > $null; "
                    f"$t.GetElementsByTagName('text')[1].AppendChild($t.CreateTextNode('{ps_msg}')) > $null; "
                    "$n = [Windows.UI.Notifications.ToastNotification]::new($t); "
                    "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('JARVIS').Show($n)"
                )
                subprocess.run(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
                    capture_output=True, timeout=8, check=False,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except Exception:
                pass
        elif _OS == "Darwin":
            try:
                t = title.replace('"', "")
                m = message.replace('"', "")
                subprocess.run(["osascript", "-e", f'display notification "{m}" with title "{t}"'],
                               capture_output=True, timeout=5, check=False)
            except Exception:
                pass
        else:
            try:
                subprocess.run(["notify-send", title, message], capture_output=True, timeout=5, check=False)
            except Exception:
                pass

    threading.Thread(target=_run, name="desktop-notify", daemon=True).start()
    return True
