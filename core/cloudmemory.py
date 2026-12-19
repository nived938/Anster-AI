"""core/cloudmemory.py — export/sync helpers for Mark 60's self-hosted Cloud Body."""
from __future__ import annotations

import json
import time
from pathlib import Path

from core.paths import data_dir, memory_dir


def key() -> bytes | None:
    """Return local cloud-memory encryption key bytes if configured, else None."""
    kp = data_dir() / "config" / "cloud_memory.key"
    try:
        if kp.is_file():
            raw = kp.read_bytes()
            return raw if len(raw) >= 16 else None
    except OSError:
        pass
    return None


class CloudError(RuntimeError):
    pass


def present() -> bool:
    return key() is not None


def status() -> dict:
    return {"state": state(), "present": present()}


def create(*_a, **_kw) -> dict:
    raise CloudError("Self-hosted cloud memory server is not configured.")


def unlock(*_a, **_kw) -> dict:
    raise CloudError("Self-hosted cloud memory server is not configured.")


def restore(*_a, **_kw) -> dict:
    raise CloudError("Self-hosted cloud memory server is not configured.")


def change_passphrase(*_a, **_kw) -> dict:
    raise CloudError("Self-hosted cloud memory server is not configured.")


def adopt_key(*_a, **_kw) -> None:
    return None


def forget() -> None:
    kp = data_dir() / "config" / "cloud_memory.key"
    try:
        if kp.is_file():
            kp.unlink()
    except OSError:
        pass


def state() -> str:
    """Lightweight status for the Cloud Memory panel."""
    return "ready" if key() else "local-only"


def export_bundle(dest: Path | None = None) -> dict:
    """Export non-secret local memory (long-term, routines, journal) as JSON."""
    out_dir = dest or (data_dir() / "exports")
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle: dict = {"exported_at": round(time.time(), 1), "app": "JARVIS", "files": {}}
    mem = memory_dir()
    for name in ("long_term.json", "routines.json", "journal.json"):
        p = mem / name
        if p.is_file():
            try:
                bundle["files"][name] = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
    target = out_dir / f"jarvis_memory_{time.strftime('%Y%m%d_%H%M%S')}.json"
    target.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"ok": True, "path": str(target), "size": target.stat().st_size}
