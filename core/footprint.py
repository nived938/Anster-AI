"""core/footprint.py — lightweight disk/memory usage snapshot for diagnostics."""
from __future__ import annotations

from pathlib import Path

from core.paths import data_dir


def dir_size_bytes(path: Path, max_files: int = 2000) -> int:
    total = 0
    count = 0
    try:
        for p in path.rglob("*"):
            if p.is_file():
                try:
                    total += p.stat().st_size
                except OSError:
                    pass
                count += 1
                if count >= max_files:
                    break
    except OSError:
        pass
    return total


def task_path(name: str) -> str:
    clean = "".join(c for c in str(name or "task") if c.isalnum() or c in "-_")
    return f"\\JARVIS\\{clean}"


def launchd_label(name: str) -> str:
    clean = "".join(c for c in str(name or "task").lower() if c.isalnum() or c in "-.")
    return f"local.jarvis.{clean}"


def unit_name(name: str) -> str:
    clean = "".join(c for c in str(name or "task").lower() if c.isalnum() or c in "-_")
    return f"jarvis-{clean}.service"


def summary() -> dict:
    root = data_dir()
    out = {}
    for name in ("config", "memory", "logs", "phoneapp", "user_plugins", "models"):
        p = root / name
        out[name] = dir_size_bytes(p) if p.is_dir() else 0
    return out
