"""providers/_voice_cache.py — local LRU disk cache for short synthesized PCM phrases."""
from __future__ import annotations

import hashlib
import threading
import time
from pathlib import Path

from core.paths import voice_cache_dir

_MAX_BYTES = 24 * 1024 * 1024
_lock = threading.Lock()


def _key_path(text: str, voice: str, sample_rate: int = 24000, folder: Path | None = None) -> Path:
    digest = hashlib.md5(f"{voice}|{sample_rate}|{text}".encode("utf-8")).hexdigest()
    return (folder or voice_cache_dir()) / f"{digest}.pcm"


def get(text: str, voice: str, sample_rate: int = 24000, folder: Path | None = None) -> bytes | None:
    p = _key_path(text, voice, sample_rate, folder)
    with _lock:
        try:
            data = p.read_bytes()
            p.touch()
            return data if data else None
        except OSError:
            return None


def put(text: str, voice: str, pcm: bytes, sample_rate: int = 24000,
        folder: Path | None = None, max_bytes: int = _MAX_BYTES) -> bool:
    if not pcm or len(text or "") > 240:
        return False
    p = _key_path(text, voice, sample_rate, folder)
    with _lock:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".tmp")
            tmp.write_bytes(bytes(pcm))
            tmp.replace(p)
            _prune(p.parent, max_bytes)
            return True
        except OSError:
            return False


def _prune(root: Path, max_bytes: int) -> None:
    files = []
    total = 0
    for f in root.glob("*.pcm"):
        try:
            st = f.stat()
            files.append((st.st_mtime, st.st_size, f))
            total += st.st_size
        except OSError:
            continue
    if total <= max_bytes:
        return
    files.sort(key=lambda x: x[0])
    for _mt, sz, f in files:
        if total <= max_bytes:
            break
        try:
            f.unlink()
            total -= sz
        except OSError:
            pass
