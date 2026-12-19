"""core/plugin_libs.py — checksum-verified pure-Python PyPI wheel installer
into an isolated user_libs/ directory for user plugins."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from core.paths import user_libs_dir

MAX_WHEEL_BYTES = 25 * 1024 * 1024
_PKG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]{0,80}$")


def ensure_on_path() -> Path:
    d = user_libs_dir()
    d.mkdir(parents=True, exist_ok=True)
    s = str(d)
    if s not in sys.path:
        sys.path.append(s)
    return d


def plan(package: str, timeout: float = 15.0) -> dict:
    name = (package or "").strip()
    if not _PKG_RE.match(name):
        return {"ok": False, "error": "invalid-package-name"}
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            doc = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"ok": False, "error": f"not-found ({e})"}
    info = doc.get("info") or {}
    version = str(info.get("version") or "")
    urls = doc.get("urls") or []
    wheel = None
    for u in urls:
        fn = str(u.get("filename") or "")
        if fn.endswith("py3-none-any.whl"):
            wheel = u
            break
    if not wheel:
        return {"ok": False, "error": "no-wheel", "package": name, "version": version}
    size = int(wheel.get("size") or 0)
    if size > MAX_WHEEL_BYTES:
        return {"ok": False, "error": "too-big", "size": size}
    return {
        "ok": True,
        "package": str(info.get("name") or name),
        "version": version,
        "url": str(wheel["url"]),
        "filename": str(wheel["filename"]),
        "size": size,
        "sha256": str((wheel.get("digests") or {}).get("sha256") or ""),
    }


def install(package: str, timeout: float = 30.0) -> dict:
    p = plan(package, timeout=timeout)
    if not p.get("ok"):
        return p
    dest_dir = ensure_on_path()
    tmp_whl = dest_dir / f".{p['filename']}.tmp"
    try:
        with urllib.request.urlopen(p["url"], timeout=timeout) as resp:
            data = resp.read(MAX_WHEEL_BYTES + 1)
        if len(data) > MAX_WHEEL_BYTES:
            return {"ok": False, "error": "too-big"}
        if p["sha256"]:
            got = hashlib.sha256(data).hexdigest()
            if got.lower() != p["sha256"].lower():
                return {"ok": False, "error": "bad-file"}
        tmp_whl.write_bytes(data)
        with zipfile.ZipFile(tmp_whl) as zf:
            for member in zf.namelist():
                if member.startswith("/") or ".." in Path(member).parts:
                    return {"ok": False, "error": "unsafe-wheel"}
            zf.extractall(dest_dir)
        return {"ok": True, "package": p["package"], "version": p["version"]}
    except Exception as e:
        return {"ok": False, "error": str(e)}
    finally:
        try:
            if tmp_whl.exists():
                tmp_whl.unlink()
        except OSError:
            pass


def list_installed() -> list[str]:
    d = user_libs_dir()
    if not d.is_dir():
        return []
    return sorted(p.name.split("-")[0] for p in d.glob("*.dist-info"))


def remove(package: str) -> bool:
    d = user_libs_dir()
    if not d.is_dir():
        return False
    norm = re.sub(r"[-_.]+", "_", (package or "").strip().lower())
    removed = False
    for child in list(d.iterdir()):
        cn = re.sub(r"[-_.]+", "_", child.name.lower())
        if cn.startswith(norm):
            if child.is_dir():
                shutil.rmtree(child, ignore_errors=True)
            else:
                child.unlink(missing_ok=True)
            removed = True
    return removed
