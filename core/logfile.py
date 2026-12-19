"""core/logfile.py — rolling secret-scrubbed log file under logs/assistant.log."""
from __future__ import annotations

import threading
import time
from pathlib import Path

from core.paths import logs_dir
from core.user_error import scrub

_MAX_BYTES = 2 * 1024 * 1024
_lock = threading.Lock()


def path() -> Path:
    return logs_dir() / "assistant.log"


def write(tag: str, message: str) -> None:
    p = path()
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"{ts} [{tag}] {scrub(message).rstrip()}\n"
    with _lock:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.exists() and p.stat().st_size > _MAX_BYTES:
                bak = p.with_suffix(".log.1")
                try:
                    if bak.exists():
                        bak.unlink()
                    p.replace(bak)
                except OSError:
                    pass
            with p.open("a", encoding="utf-8", errors="replace") as f:
                f.write(line)
        except OSError:
            pass


def tail(lines: int = 80) -> str:
    p = path()
    try:
        all_lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(all_lines[-max(1, int(lines)):])
    except OSError:
        return ""
