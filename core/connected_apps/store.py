"""core/connected_apps/store.py — persists connected MCP app configs with protected secrets."""
from __future__ import annotations

import json
import re
import threading
import unicodedata
from pathlib import Path

from core import secretstore
from core.paths import memory_dir

_FILE = "connected_apps.json"
_lock = threading.RLock()


def _path() -> Path:
    return memory_dir() / _FILE


def _read() -> dict:
    try:
        doc = json.loads(_path().read_text(encoding="utf-8"))
        if isinstance(doc, dict) and isinstance(doc.get("apps"), dict):
            return doc
    except (OSError, ValueError):
        pass
    return {"version": 1, "apps": {}}


def _write(doc: dict) -> None:
    p = _path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)


def make_key(title: str, taken: set[str] | None = None) -> str:
    norm = unicodedata.normalize("NFKC", str(title or "app")).casefold()
    base = re.sub(r"[^\w]+", "_", norm).strip("_") or "app"
    used = taken or set()
    if base not in used:
        return base
    i = 2
    while f"{base}_{i}" in used:
        i += 1
    return f"{base}_{i}"


def _secret_name(key: str, field: str) -> str:
    return f"connected_apps:{key}:{field}"


def list_apps() -> list[dict]:
    with _lock:
        apps = _read()["apps"]
        out = []
        for k, v in sorted(apps.items(), key=lambda kv: str(kv[1].get("title", kv[0])).casefold()):
            row = dict(v)
            row["key"] = k
            out.append(row)
        return out


def get(key: str) -> dict | None:
    with _lock:
        v = _read()["apps"].get(key)
        return dict(v) if isinstance(v, dict) else None


def save(key: str, entry: dict, secrets_map: dict[str, str] | None = None) -> dict:
    with _lock:
        doc = _read()
        data = dict(entry)
        if secrets_map:
            stored = dict(data.get("secrets") or {})
            for fld, val in secrets_map.items():
                if val:
                    stored[fld] = secretstore.protect(str(val), _secret_name(key, fld))
            data["secrets"] = stored
        doc["apps"][key] = data
        _write(doc)
        return dict(data)


def reveal_secret(key: str, field: str) -> str:
    app = get(key)
    if not app:
        return ""
    stored = (app.get("secrets") or {}).get(field, "")
    return secretstore.reveal(stored, _secret_name(key, field))


def remove(key: str) -> bool:
    with _lock:
        doc = _read()
        if key not in doc["apps"]:
            return False
        doc["apps"].pop(key)
        _write(doc)
        return True


def add_always(key: str, tool_name: str) -> None:
    with _lock:
        doc = _read()
        app = doc["apps"].get(key)
        if not app:
            return
        cur = list(app.get("always") or [])
        if tool_name not in cur:
            cur.append(tool_name)
            app["always"] = cur
            _write(doc)


def clear_always(key: str) -> None:
    with _lock:
        doc = _read()
        app = doc["apps"].get(key)
        if not app:
            return
        app["always"] = []
        _write(doc)
