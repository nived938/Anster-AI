"""
Disk Map — what is filling a drive or a folder, as a live treemap on the HUD.

    "what's taking up space on my computer?"  → the system drive is scanned; the
    "scan my D drive"                           map fills in while it is read, then
    "how big is my Downloads folder?"           every block can be opened
    "show me the Windows folder"              → the map zooms to that folder
    "go back" / "close it"                    → one folder up / the HUD goes back

THE MAP IS LIVE (_disk_map_core.py)
    Every block is a folder or a file; its area is its size and its colour the
    kind of files that fill it (video, images, programs…). Click a folder to
    zoom in, right-click or Backspace to come back, a part of the path at the
    top to jump there. Hover anything for its size and share. EXPLORER shows
    the selected item in Windows Explorer; RESCAN reads the drive again.
    Nothing is ever deleted or moved.

INSTALL
    Drop disk_map.py and _disk_map_core.py into plugins/ next to Live Panels'
    _live_panels_core.py, and restart. No key, no account, no new package: the
    scan uses only Python's standard library, the map PyQt6, which the assistant
    already has.

NOTHING HERE KNOWS A LANGUAGE
    Results are facts — names and sizes as they are on disk — and the assistant
    says them in the user's language.
"""
from __future__ import annotations

# ── Embedded helper module loader (auto-generated single-file bundle) ─────────
def _install_embedded_plugins(payloads: dict[str, str], plugin_file: str, plugin_mod_name: str) -> None:
    import base64
    import importlib.abc
    import importlib.util
    import sys
    import types
    import zlib
    from pathlib import Path

    plugins_dir = str(Path(plugin_file).resolve().parent)
    pkg = sys.modules.get("plugins")
    if pkg is None:
        pkg = types.ModuleType("plugins")
        pkg.__path__ = [plugins_dir]
        pkg.__package__ = "plugins"
        sys.modules["plugins"] = pkg
    elif hasattr(pkg, "__path__") and plugins_dir not in pkg.__path__:
        pkg.__path__.append(plugins_dir)

    if "." in plugin_mod_name:
        p_name, short = plugin_mod_name.rsplit(".", 1)
        parent = sys.modules.get(p_name)
        cur_mod = sys.modules.get(plugin_mod_name)
        if parent is not None and cur_mod is not None:
            setattr(parent, short, cur_mod)

    registry = getattr(sys, "_jarvis_embedded_plugins", None)
    if registry is None:
        registry = {}
        sys._jarvis_embedded_plugins = registry
    for mod_name, b64_blob in payloads.items():
        if mod_name not in registry:
            src = zlib.decompress(base64.b64decode(b64_blob.encode("ascii"))).decode("utf-8")
            registry[mod_name] = (src, plugin_file)

    class _EmbeddedLoader(importlib.abc.Loader):
        def __init__(self, fullname: str):
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            src, origin = registry[self.fullname]
            module.__file__ = origin
            module.__package__ = self.fullname.rpartition(".")[0]
            if "." in self.fullname:
                p_name, c_name = self.fullname.rsplit(".", 1)
                parent = sys.modules.get(p_name)
                if parent is not None:
                    setattr(parent, c_name, module)
            code = compile(src, f"<embedded:{self.fullname}@{origin}>", "exec")
            exec(code, module.__dict__)

    class _EmbeddedFinder(importlib.abc.MetaPathFinder):
        _is_jarvis_embedded_finder = True

        def find_spec(self, fullname, path=None, target=None):
            if fullname in registry:
                return importlib.util.spec_from_loader(fullname, _EmbeddedLoader(fullname))
            return None

    if not any(getattr(f, "_is_jarvis_embedded_finder", False) for f in sys.meta_path):
        sys.meta_path.append(_EmbeddedFinder())

_EMBEDDED_PAYLOADS = {
    'plugins._disk_map_core': (
        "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"
        "e7vxRrKbZDpyvBjDRQhIcYGYG4BT7x8HZ2WmfmjcItG/OaXQe1C28SVIrPdQQqWvVqyVoavd02xH+PHDgwfupBLv+Qfq0Rg8"
        "QEqiFP0uchRnvyzaEXYj8VCVcDtmRnTrCTIsAnn/YS6kiDPT6os4gcCIOQnSc8S0Zu6EkGFJxwm35xmHysgKezvt1GidcEVm"
        "ZOKelB2a5neLQSLxQWbpzHYPsd3i2zTkdm+n5sfnqyZ4eGfS2cnUas7UmDMOLcKpy9o6unO1/X2s3js6nmtJMOTy6BzNINlY"
        "dp2EBRJFsOGFUneNPFw1t1Nz9DRTraTfhBnNuWSIhaPUqDscZ7dU2syNI8EI6qoWrOg1gxekgmAGoK9YoG/QsubThHmaxik3"
        "noZxkPLiIRj/uTVjQNda8EHbRfQJ+rF5in2TKVXcd03OTS0cI0Qr0raLJH0Fv8DkBb0pctf+4gQ5mi/av0rl8knj61ZOPmhz"
        "KBYU3swVNnkVXWAT7HN1hj9tVm8wDYj5qqlHWMDIxh+34U4YJ4PjdRQPNqvwWTlmuaYkO6GcmVS+xarW1rfGevE0VeBeM7WM"
        "/d97Sh6kdEbmjhQdzW/jvHniPudLH7EkbZGXBp35zICntC4syWMPPFDG4Xw8ZfIGcYsz3nizxfc22+2Q5pcsEQuDUsyPDZvO"
        "/lPWYNBcQqo0wfUoCstskThPHHkV6Hcif7YoMPBzSH6fLRZY6tqYCdpVZbWZcD4iUPI+xyx0yLDD6zW1usot5MWUms2nnUTT"
        "X7MAhAXlhQbF0r95TsNpx6Ntms10G9SCpQGSLSCzVIE8Xn1BISq4OiQm85l0lh/MthT4Xnb7/ZqJUiJx/F0XzKVotOpxDads"
        "xuVuCJPKjmwh0r9mPBlpHpessTBsJT6PC7GFjd0LC/17NfVIDPzCUxswNzrUqSY4ybQdju7pd9lzytHs0JZLpeAyXfVCWuXa"
        "TCea+yTr8Cn2i6taVJ9lZmVEe4ubkNkab6b2js44xMICuDvqiKdnzo8TPqed2fDW6c1kVy6eKoxSIsbh8IXBrTeyfprIAFjq"
        "gqr9lL08L/ddhRVwOCmx50zWI/ZL5vG0CWQkHItsrWSVkXzqXHl6cle0ot5qntoh/ru/nGNfUWuNqic2rTBIo4jYNDM5epUV"
        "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"
    ),
    'plugins._live_panels_core': (
        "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"
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import types

PLUGIN = {
    # For the plugin manager (core/plugin_loader): never sent to a model.
    "level": "basic",
    "label": "Disk map",
    # Inline, not behind use_feature (core/tool_budget): behind it the model
    # saw one line and answered computer and disk questions with the plain
    # numbers tool — measured, 2 of 12 opened the panel; inline, 11 of 12.
    "tier": "core",
    "summary": "Shows what fills your disk or a folder, as a map you can click into. Deletes nothing.",
    "setup": [
        "Say: \"What's taking up space on my computer?\" or \"How big is my Downloads folder?\"",
        "Click a block to zoom in; right-click to go back.",
        "It only looks: nothing is ever deleted or moved.",
    ],
    "name": "disk_map",
    "brief": ("A live, clickable map of what fills a drive or folder (disk space, biggest "
              "files and folders). Read-only."),
    "description": (
        "Shows a LIVE, clickable disk-space map (treemap) on the HUD and returns what takes the "
        "most space. action='scan': scan a drive or folder — pass 'path' as a drive letter "
        "('C', 'D'), a known folder ('downloads', 'desktop', 'documents', 'pictures', 'videos', "
        "'music', 'home', 'appdata', 'temp', 'program files') or a full path; empty = the system "
        "drive. action='focus': zoom the open map to a folder or file by name ('folder'). "
        "action='up': one folder back. action='close': close the map. Use this for any question "
        "about disk space, storage, what fills the disk, the biggest files or folders, or how big "
        "a folder is. It never deletes anything: suggest what could be cleaned, the user decides."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "'scan', 'focus', 'up' or 'close'",
            },
            "path": {
                "type": "STRING",
                "description": "For 'scan': drive letter, known folder name or full path; empty = system drive",
            },
            "folder": {
                "type": "STRING",
                "description": "For 'focus': the folder or file name to show, e.g. 'Windows', 'node_modules'",
            },
            "fresh": {
                "type": "BOOLEAN",
                "description": "For 'scan': true to scan again even if a recent scan exists",
            },
        },
        "required": ["action"],
    },
}

_WAIT_S = 12          # answer with the facts if the scan is this quick, report later otherwise


def _log(player, text: str) -> None:
    # The log file only: the activity panel shows what the assistant says.
    print(f"[DiskMap] {text}")


_NEEDS_LIVE_PANELS = (
    "Disk Map needs the Live Panels plugin (its _live_panels_core.py), which is not in the "
    "plugins folder. Put it there and restart the assistant."
)


def _has_live_panels() -> bool:
    """The map is drawn in Live Panels' frame; checked by file so the user hears what to
    install instead of an import error."""
    # By module, not by file: inside a build the plugins are compiled into the
    # program and no .py sits beside it (core/bundle).
    import importlib.util
    try:
        return importlib.util.find_spec("plugins._live_panels_core") is not None
    except (ImportError, ValueError):
        return False


def _load():
    try:
        from plugins import _disk_map_core as dm
        from plugins import _live_panels_core as lb
    except ImportError:  # loaded outside the package
        import _disk_map_core as dm  # type: ignore
        import _live_panels_core as lb  # type: ignore
    return lb, dm


def _hook_close(player, lb) -> None:
    """Make "close it" (the UI's stop_video) close the panels too — once, on this UI.
    The same flag as Live Panels', so the two plugins never wrap it twice."""
    if player is None or getattr(player, "_live_panels_hooked", False):
        return
    original = getattr(player, "stop_video", None)
    if not callable(original):
        return

    def stop_video(self, *a, **kw):
        try:
            lb.close_all()
        except Exception:
            pass
        return original(*a, **kw)

    try:
        player.stop_video = types.MethodType(stop_video, player)
        player._live_panels_hooked = True
    except Exception:
        pass


def _scan(player, dm, target: str, fresh: bool) -> str:
    root = dm.resolve(target)
    if not root:
        return (f"status=failed reason=no drive or folder called '{target}' was found. "
                "Ask the user which drive or folder they mean.")
    sc = dm.get_scan(root, fresh=fresh)
    shown = bool(player) and dm.show(player, sc)
    _log(player, f"Disk map: scanning {root}" if sc.state == "running" else f"Disk map: {root}")
    lead = ("A live disk map is now on the HUD (the user can click folders to zoom in). "
            if shown else "The map could not be shown. ")
    if sc.done.wait(_WAIT_S):
        if sc.state != "done":
            return f"status=failed reason=the scan of {root} stopped: {sc.error}"
        return (lead + dm.describe(sc) + " Answer briefly in the user's language: what takes the "
                "most space and, if useful, where space could be freed. Never offer to delete "
                "files yourself.")

    def report(done_sc) -> None:
        if done_sc.state != "done" or not dm.visible():
            return                              # closed meanwhile: the result waits on the map
        say = getattr(player, "request_say", None)
        if callable(say):
            say("[Disk Map] The disk scan has finished. " + dm.describe(done_sc)
                + " Tell the user briefly, in their language, what takes the most space and "
                  "where space could be freed. Do not call any tool for this.")

    if player is not None:
        sc.when_done(report)
    with sc.lock:
        files = sc.prog.get("files", 0)
    return (lead + f"status=running Scanning {root} — {files:,} files read so far; the map fills "
            "in live and the results will be reported when it finishes. Tell the user briefly "
            "that the scan is underway.")


def _focus(dm, folder: str) -> str:
    if not folder:
        return "status=ask question=which folder the user wants to see"
    if not dm.visible():
        return "status=failed reason=no disk map is open; scan first (action='scan')"
    found = dm.focus(folder)
    if not found:
        return f"status=failed reason=no folder or file called '{folder}' is in the scanned part"
    node, path = found
    b = dm.board()
    sc = b.scan if b else None
    if node[dm.KIND] == 0 and node[dm.KIDS] is None:
        return (f"status=done Showing {path} ({dm.fmt_size(node[dm.SIZE])}); its contents are "
                "being scanned now and appear on the map in a moment.")
    if node[dm.KIND] == 0 and sc is not None:
        return ("status=done " + dm.describe(sc, node, path)
                + " Answer briefly in the user's language.")
    return f"status=done Selected the file {path}: {dm.fmt_size(node[dm.SIZE])}."


def run(parameters: dict, player=None, session_memory=None) -> str:
    action = str(parameters.get("action") or "scan").strip().lower()
    path = str(parameters.get("path") or "").strip()
    folder = str(parameters.get("folder") or "").strip()
    fresh = str(parameters.get("fresh") or "").strip().lower() in ("true", "1", "yes")
    if not _has_live_panels():
        _log(player, _NEEDS_LIVE_PANELS)
        return f"status=failed reason={_NEEDS_LIVE_PANELS} Tell the user exactly this."
    try:
        lb, dm = _load()
    except ImportError as e:
        return f"status=failed reason={_NEEDS_LIVE_PANELS} ({e})"
    try:
        _hook_close(player, lb)
        if action in ("close", "hide", "stop"):
            lb.close_all()
            return "status=done closed=disk map"
        if action in ("up", "back"):
            dm.up()
            return "status=done went one folder up"
        if action in ("focus", "open", "show", "zoom"):
            if folder or not path:
                return _focus(dm, folder or path)
        return _scan(player, dm, path, fresh)
    except Exception as e:
        return f"status=failed reason=disk_map: {type(e).__name__}: {e}"
