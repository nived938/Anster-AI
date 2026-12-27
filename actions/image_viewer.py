"""actions/image_viewer.py — Show images in the HUD from local disk or the web.

Supports displaying more than 3 images at once (responsive thumbnail grid) and
selecting any single image (by click, 1-based index, or title) to show only that
image full-surface inside the HUD.

Follows Mark 60/AGENTS.md: no Qt imports, never raises, handles player=None.
"""
from __future__ import annotations

import glob
import threading
from pathlib import Path
from typing import Any

from core import outcome

_IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg"}
_MAX_ITEMS = 24

_lock = threading.Lock()
_session: dict[str, Any] = {
    "items": [],
    "title": "",
    "selected": None,  # 0-based int or None when in gallery mode
}


def _is_url(s: str) -> bool:
    low = (s or "").strip().lower()
    return low.startswith("http://") or low.startswith("https://")


def _log(player, text: str) -> None:
    if player is not None and hasattr(player, "write_log"):
        try:
            player.write_log(text)
        except Exception:
            pass


def _collect_disk_paths(paths: list[str], folder: str = "", pattern: str = "") -> list[dict[str, str]]:
    found: list[Path] = []
    seen: set[str] = set()

    def _add(p: Path) -> None:
        if len(found) >= _MAX_ITEMS:
            return
        try:
            rp = p.expanduser().resolve()
        except Exception:
            return
        if not rp.is_file() or rp.suffix.lower() not in _IMG_EXTS:
            return
        key = str(rp).lower()
        if key in seen:
            return
        seen.add(key)
        found.append(rp)

    for raw in paths:
        s = str(raw or "").strip()
        if not s:
            continue
        if any(ch in s for ch in ("*", "?", "[")):
            for match in sorted(glob.glob(s, recursive=False)):
                _add(Path(match))
            continue
        p = Path(s).expanduser()
        if p.is_dir():
            kids = sorted(
                (k for k in p.iterdir() if k.is_file() and k.suffix.lower() in _IMG_EXTS),
                key=lambda x: x.stat().st_mtime,
                reverse=True,
            )
            for k in kids:
                _add(k)
        else:
            _add(p)

    if folder:
        fp = Path(folder).expanduser()
        if fp.is_dir():
            kids = sorted(
                (k for k in fp.iterdir() if k.is_file() and k.suffix.lower() in _IMG_EXTS),
                key=lambda x: x.stat().st_mtime,
                reverse=True,
            )
            for k in kids:
                _add(k)

    if pattern:
        for match in sorted(glob.glob(pattern, recursive=False)):
            _add(Path(match))

    return [
        {
            "source": str(p),
            "local_path": str(p),
            "title": p.name[:64],
            "caption": str(p.parent),
            "origin": "DISK",
            "page_url": "",
        }
        for p in found
    ]


def _search_web_images(query: str, max_results: int = 8) -> tuple[list[dict[str, str]], str]:
    q = (query or "").strip()
    if not q:
        return [], "no search query was given"
    count = max(1, min(int(max_results or 8), 18))
    try:
        from ddgs import DDGS
    except Exception as exc:
        return [], f"ddgs is not available: {exc}"

    try:
        with DDGS() as ddgs:
            raw = list(ddgs.images(q, max_results=count) or [])
    except Exception as exc:
        return [], f"web image search failed: {exc}"

    items: list[dict[str, str]] = []
    seen: set[str] = set()
    for row in raw:
        if not isinstance(row, dict):
            continue
        img_url = str(row.get("image") or row.get("thumbnail") or "").strip()
        if not _is_url(img_url) or img_url in seen:
            continue
        seen.add(img_url)
        items.append(
            {
                "source": img_url,
                "local_path": "",
                "title": str(row.get("title") or q).strip()[:64],
                "caption": str(row.get("source") or row.get("url") or "").strip()[:140],
                "origin": "WEB",
                "page_url": str(row.get("url") or img_url).strip(),
            }
        )
        if len(items) >= count:
            break
    if not items:
        return [], f"no web images found for {q!r}"
    return items, ""


def _present(player, items: list[dict[str, str]], title: str, selected: int | None = None) -> None:
    with _lock:
        _session["items"] = list(items)
        _session["title"] = title
        _session["selected"] = selected

    if player is None:
        return
    if hasattr(player, "show_images"):
        try:
            player.show_images(items, title=title, selected=selected)
            return
        except Exception:
            pass
    if len(items) == 1 and hasattr(player, "show_image"):
        try:
            src = items[0].get("local_path") or items[0].get("source") or ""
            player.show_image(src, items[0].get("title") or title)
        except Exception:
            pass


def _resolve_index(items: list[dict[str, str]], index: Any = None, title_query: str = "") -> int | None:
    if not items:
        return None
    if index is not None and str(index).strip() != "":
        try:
            idx = int(index)
        except (TypeError, ValueError):
            idx = -999
        if 1 <= idx <= len(items):
            return idx - 1
        if idx == 0:
            return 0
    q = (title_query or "").strip().lower()
    if q:
        for i, it in enumerate(items):
            if q in it.get("title", "").lower() or q in it.get("caption", "").lower():
                return i
    return None


def _summary(items: list[dict[str, str]], max_names: int = 6) -> str:
    names = [f"#{i + 1} {it.get('title', '')[:32]}" for i, it in enumerate(items[:max_names])]
    if len(items) > max_names:
        names.append(f"...(+{len(items) - max_names} more)")
    return "; ".join(names)


def image_viewer(parameters=None, response=None, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "").strip().lower()

        if not action:
            if params.get("query"):
                action = "search_web"
            elif params.get("urls") or params.get("url"):
                action = "open_url"
            elif params.get("paths") or params.get("path") or params.get("folder") or params.get("pattern"):
                action = "open_disk"
            elif params.get("index") is not None:
                action = "select"
            else:
                return outcome.failed("image_viewer", "specify action: open_disk | open_url | search_web | select | gallery | next | prev | close")

        if action in ("open_disk", "disk", "local", "open_folder", "folder"):
            paths: list[str] = []
            if params.get("path"):
                paths.append(str(params["path"]))
            if isinstance(params.get("paths"), list):
                paths.extend(str(p) for p in params["paths"] if p)
            elif isinstance(params.get("paths"), str) and params["paths"].strip():
                paths.extend(s.strip() for s in params["paths"].split(",") if s.strip())
            folder = str(params.get("folder") or "").strip()
            pattern = str(params.get("pattern") or "").strip()
            items = _collect_disk_paths(paths, folder=folder, pattern=pattern)
            if not items:
                return outcome.failed("image_viewer", "no supported image files found at the given path/folder")
            title = str(params.get("title") or (Path(folder).name if folder else "DISK IMAGES"))
            sel = _resolve_index(items, params.get("index"), str(params.get("select") or ""))
            if len(items) == 1 and sel is None:
                sel = 0
            _present(player, items, title, selected=sel)
            _log(player, f"Images: showing {len(items)} from disk ({title}).")
            return outcome.done(
                "image_viewer",
                mode="focus" if sel is not None else "gallery",
                origin="disk",
                count=len(items),
                selected=(sel + 1) if sel is not None else None,
                items=_summary(items),
            )

        if action in ("open_url", "url", "urls", "web_url"):
            raw_urls: list[str] = []
            if params.get("url"):
                raw_urls.append(str(params["url"]).strip())
            if isinstance(params.get("urls"), list):
                raw_urls.extend(str(u).strip() for u in params["urls"] if u)
            elif isinstance(params.get("urls"), str) and params["urls"].strip():
                raw_urls.extend(u.strip() for u in params["urls"].split(",") if u.strip())
            urls = [u for u in raw_urls if _is_url(u)][:_MAX_ITEMS]
            if not urls:
                return outcome.failed("image_viewer", "no valid http(s) image URLs provided")
            items = [
                {
                    "source": u,
                    "local_path": "",
                    "title": (u.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1] or f"Web Image {i + 1}")[:64],
                    "caption": u[:140],
                    "origin": "WEB",
                    "page_url": u,
                }
                for i, u in enumerate(urls)
            ]
            title = str(params.get("title") or "WEB IMAGES")
            sel = _resolve_index(items, params.get("index"), "")
            if len(items) == 1 and sel is None:
                sel = 0
            _present(player, items, title, selected=sel)
            _log(player, f"Images: loading {len(items)} web image(s).")
            return outcome.done(
                "image_viewer",
                mode="focus" if sel is not None else "gallery",
                origin="web",
                count=len(items),
                selected=(sel + 1) if sel is not None else None,
                items=_summary(items),
            )

        if action in ("search_web", "search", "web", "find"):
            query = str(params.get("query") or params.get("search") or "").strip()
            count = int(params.get("count") or params.get("max_results") or 8)
            items, err = _search_web_images(query, max_results=count)
            if err:
                return outcome.failed("image_viewer", err, query=query)
            title = str(params.get("title") or query[:44])
            sel = _resolve_index(items, params.get("index"), "")
            _present(player, items, title, selected=sel)
            _log(player, f"Images: found {len(items)} web images for '{query}'.")
            return outcome.done(
                "image_viewer",
                mode="focus" if sel is not None else "gallery",
                origin="web_search",
                query=query,
                count=len(items),
                selected=(sel + 1) if sel is not None else None,
                items=_summary(items),
            )

        if action in ("select", "focus", "pick", "open_index"):
            with _lock:
                items = list(_session["items"])
            if not items:
                return outcome.failed("image_viewer", "no images are currently open in the HUD gallery")
            idx = _resolve_index(items, params.get("index"), str(params.get("title") or params.get("query") or ""))
            if idx is None:
                return outcome.failed("image_viewer", f"could not find that image; choose 1..{len(items)}")
            with _lock:
                _session["selected"] = idx
            if player is not None and hasattr(player, "select_image"):
                try:
                    player.select_image(idx)
                except Exception:
                    pass
            picked = items[idx]
            _log(player, f"Image #{idx + 1} selected: {picked.get('title', '')}")
            return outcome.done(
                "image_viewer",
                mode="focus",
                selected=idx + 1,
                total=len(items),
                title=picked.get("title", ""),
                origin=picked.get("origin", ""),
            )

        if action in ("gallery", "grid", "all", "back"):
            with _lock:
                items = list(_session["items"])
                _session["selected"] = None
            if not items:
                return outcome.failed("image_viewer", "no images are currently open in the HUD gallery")
            if player is not None and hasattr(player, "select_image"):
                try:
                    player.select_image(None)
                except Exception:
                    pass
            return outcome.done("image_viewer", mode="gallery", count=len(items))

        if action in ("next", "prev", "previous"):
            with _lock:
                items = list(_session["items"])
                cur = _session["selected"]
            if not items:
                return outcome.failed("image_viewer", "no images are currently open")
            delta = 1 if action == "next" else -1
            nxt = (0 if cur is None else (cur + delta) % len(items))
            with _lock:
                _session["selected"] = nxt
            if player is not None and hasattr(player, "select_image"):
                try:
                    player.select_image(nxt)
                except Exception:
                    pass
            return outcome.done(
                "image_viewer",
                mode="focus",
                selected=nxt + 1,
                total=len(items),
                title=items[nxt].get("title", ""),
            )

        if action in ("close", "hide", "clear"):
            with _lock:
                _session["items"] = []
                _session["selected"] = None
            if player is not None:
                if hasattr(player, "close_images"):
                    try:
                        player.close_images()
                    except Exception:
                        pass
                elif hasattr(player, "stop_video"):
                    try:
                        player.stop_video()
                    except Exception:
                        pass
            return outcome.done("image_viewer", closed=True)

        return outcome.failed(
            "image_viewer",
            f"unknown action {action!r}",
            valid_actions="open_disk, open_url, search_web, select, gallery, next, prev, close",
        )
    except Exception as exc:
        return outcome.failed("image_viewer", f"image viewer error: {exc}")


TOOL = {
    "name": "image_viewer",
    "brief": (
        "Show images from disk or web inside the MAIN JARVIS HUD UI (NOT Holo Desk). "
        "Displays 4+ images at once in a gallery grid; select one to focus full-size."
    ),
    "description": (
        "ALWAYS use this tool (NEVER holo_desk) when the user asks to show, open, "
        "or display images from disk, folders, URLs, or web search inside the MAIN "
        "JARVIS HUD UI (the center display where the reactor/camera/video sit — NOT "
        "the separate Holo Desk window). "
        "For taking a webcam photo or creating/editing AI images, use ai_photo_studio instead. "
        "Can load local disk files/folders/globs (action='open_disk'), direct "
        "web image URLs (action='open_url'), or run a web image search "
        "(action='search_web', default 8 images). Displays multiple images "
        "simultaneously in a clickable thumbnail grid (4, 6, 9+ at once). "
        "The user can click any image in the HUD or ask you to select one "
        "(action='select' with 1-based 'index' or 'title') to view only that "
        "image full-size. Use action='gallery' to return to all images, "
        "'next'/'prev' to step through them, and 'close' to return to the reactor."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "open_disk | open_url | search_web | select | gallery | next | prev | close",
            },
            "path": {
                "type": "STRING",
                "description": "Single local image file path or folder path (for open_disk).",
            },
            "paths": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "List of local image file paths (for open_disk).",
            },
            "folder": {
                "type": "STRING",
                "description": "Folder containing images to display (for open_disk).",
            },
            "pattern": {
                "type": "STRING",
                "description": "Glob pattern like C:/Pics/*.png (for open_disk).",
            },
            "url": {
                "type": "STRING",
                "description": "Single web image URL (for open_url).",
            },
            "urls": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "List of web image URLs (for open_url).",
            },
            "query": {
                "type": "STRING",
                "description": "Web image search query (for search_web) or title match (for select).",
            },
            "count": {
                "type": "INTEGER",
                "description": "How many web images to fetch for search_web (default 8, max 18).",
            },
            "index": {
                "type": "INTEGER",
                "description": "1-based image number to select and show full-size.",
            },
            "title": {
                "type": "STRING",
                "description": "Gallery header title, or title substring for select.",
            },
        },
        "required": ["action"],
    },
    "handler": image_viewer,
}
