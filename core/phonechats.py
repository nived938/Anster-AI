"""core/phonechats.py — per-chat bubble history persisted for phone-app sync."""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

from core.paths import phoneapp_dir

_ID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
_KEEP_SIDES = ("user", "assistant", "system", "card", "ring", "file")
_lock = threading.Lock()


class PhoneChats:
    def __init__(self, folder: Path | None = None):
        self.dir = Path(folder) if folder else (phoneapp_dir() / "chats")

    def _path(self, cid: str) -> Path:
        if not _ID_RE.match(str(cid or "")):
            raise ValueError("invalid chat id")
        return self.dir / f"{cid}.json"

    def append(self, cid: str, side: str, text: str = "", **meta) -> dict:
        if side not in _KEEP_SIDES:
            side = "system"
        bubble = {"ts": round(time.time(), 1), "side": side, "text": str(text or "")[:4000]}
        if meta:
            bubble["meta"] = {str(k): v for k, v in list(meta.items())[:12]}
        with _lock:
            items = self._read_unlocked(cid)
            items.append(bubble)
            if len(items) > 400:
                items = items[-400:]
            self._write_unlocked(cid, items)
        return bubble

    def get(self, cid: str, limit: int = 80) -> list[dict]:
        with _lock:
            return self._read_unlocked(cid)[-max(1, int(limit)):]

    def list_chats(self) -> list[str]:
        if not self.dir.is_dir():
            return []
        return sorted(p.stem for p in self.dir.glob("*.json") if _ID_RE.match(p.stem))

    def _read_unlocked(self, cid: str) -> list[dict]:
        try:
            raw = json.loads(self._path(cid).read_text(encoding="utf-8"))
            return raw if isinstance(raw, list) else []
        except (OSError, ValueError):
            return []

    def _write_unlocked(self, cid: str, items: list[dict]) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        p = self._path(cid)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
