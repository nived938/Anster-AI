"""plugins/_screen_job.py — background screen job store (saved under screen_jobs/)."""
from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path

from core.paths import data_dir

_lock = threading.Lock()


def _dir() -> Path:
    d = data_dir() / "screen_jobs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def create(goal: str, call_on_done: bool = False) -> dict:
    job = {
        "id": uuid.uuid4().hex[:8],
        "goal": str(goal),
        "call_on_done": bool(call_on_done),
        "status": "running",
        "steps": [],
        "created": round(time.time(), 1),
    }
    save(job)
    return job


def save(job: dict) -> None:
    p = _dir() / f"{job['id']}.json"
    with _lock:
        p.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")


def recent(limit: int = 10) -> list[dict]:
    items = []
    for p in sorted(_dir().glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)[:limit]:
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return items
