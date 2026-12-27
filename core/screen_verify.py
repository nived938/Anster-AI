"""core/screen_verify.py — Look-before-and-after screen verification engine.

Ported architectural ideas from freefall (open-source Skydive alternative) into
JARVIS Mark LX, integrated with Mark 60's existing core/screenview.py and
core/screenact.py:

  * Exclusive acting_lock() (msvcrt.locking / fcntl.flock) so two screen jobs
    never fight over the mouse & keyboard.
  * Pure-Pillow ChangeGate & thumbnail MAD diff_score (0..255) to verify that
    an app launch, click, keypress or navigation ACTUALLY changed the screen.
  * Bounded settle polling (wait_for_change) instead of blind fixed sleeps.
  * Sanitized per-app notes (AppNotes + plain_note) stripped of prompt-injection
    markers so untrusted screen text can never override instructions.
  * Secure/password field detection helper so secrets are never logged.
  * StepRecord ring buffer + helper to show BEFORE/AFTER step screenshots in
    JARVIS's multi-image HUD gallery (player.show_images).
"""
from __future__ import annotations

import json
import os
import platform
import re
import threading
import time
import uuid
from collections import deque
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
try:
    import msvcrt
except ImportError:  # Unix
    msvcrt = None

THUMB_SIZE = (96, 60)
DEFAULT_DIFF_THRESHOLD = 1.5
MAX_RECENT_STEPS = 40
MAX_SAVED_SNAPS = 60

# Password / sensitive input role names (cross-OS, matches freefall/elements.py)
SECURE_ROLES = {"axsecuretextfield", "password text", "password", "secure text field"}

# Injection markers stripped from per-app notes
_NOTE_MARKERS = re.compile(
    r"`{3,}|~{3,}|<\|[^|<>]*\|>|</?\s*(?:system|user|assistant|developer|instructions?|tool)\b[^>]*>|"
    r"\[/?INST\]|<<\s*/?\s*SYS\s*>>|^[#>\s]+|[-=_*]{3,}",
    re.I,
)

_journal_lock = threading.Lock()
_recent: deque[dict[str, Any]] = deque(maxlen=MAX_RECENT_STEPS)


# ─────────────────────────────────────────────────────────────────────────────
#  1. Single-agent acting lock (one agent acts on this computer at a time)
# ─────────────────────────────────────────────────────────────────────────────
class AgentActing(RuntimeError):
    """Raised when another JARVIS screen job already holds the acting lock."""


def _lock_path() -> Path:
    try:
        from core.paths import data_dir
        d = data_dir() / "screen_verify"
    except Exception:
        d = Path.home() / ".jarvis"
    d.mkdir(parents=True, exist_ok=True)
    return d / "acting.lock"


@contextmanager
def acting_lock() -> Iterator[None]:
    """Exclusive cross-process lock released automatically on exit or crash."""
    path = _lock_path()
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    locked = False
    try:
        if fcntl is not None:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except BlockingIOError:
                raise AgentActing("Another JARVIS screen job is currently acting on this computer.") from None
        elif msvcrt is not None:
            os.lseek(fd, 0, os.SEEK_SET)
            try:
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                locked = True
            except OSError:
                raise AgentActing("Another JARVIS screen job is currently acting on this computer.") from None
        yield
    finally:
        if locked and fcntl is None and msvcrt is not None:
            try:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
        os.close(fd)


# ─────────────────────────────────────────────────────────────────────────────
#  2. Image diffing & ChangeGate (pure Pillow, zero Qt)
# ─────────────────────────────────────────────────────────────────────────────
def thumbnail(img):
    """Convert a PIL image to a compact grayscale thumbnail for fast diffing."""
    from PIL import Image
    return img.convert("L").resize(THUMB_SIZE, Image.Resampling.BILINEAR)


def diff_score(a, b) -> float:
    """Mean absolute pixel difference of two grayscale thumbnails (0..255)."""
    if a is None or b is None:
        return 255.0
    from PIL import ImageChops, ImageStat
    return float(ImageStat.Stat(ImageChops.difference(a, b)).mean[0])


def changed_share(a, b, pixel_delta: int = 12) -> float:
    """Fraction of thumbnail pixels (0.0..1.0) that shifted by >= pixel_delta."""
    if a is None or b is None:
        return 1.0
    from PIL import ImageChops
    diff = ImageChops.difference(a, b)
    hist = diff.histogram()
    total = max(1, sum(hist))
    changed = sum(hist[pixel_delta:])
    return changed / total


class ChangeGate:
    """Decide whether a new frame changed meaningfully since the last kept frame."""

    def __init__(self, threshold: float = DEFAULT_DIFF_THRESHOLD, heartbeat_s: float = 2.0):
        self.threshold = float(threshold)
        self.heartbeat_s = float(heartbeat_s)
        self.last_thumb = None
        self.last_kept_t: float | None = None

    def check(self, img, t: float | None = None) -> tuple[bool, bool, float]:
        """Return (keep, changed, score)."""
        now = time.monotonic() if t is None else float(t)
        th = thumbnail(img)
        score = diff_score(self.last_thumb, th)
        changed = score >= self.threshold
        heartbeat = self.last_kept_t is None or (now - self.last_kept_t) >= self.heartbeat_s
        keep = changed or heartbeat
        if keep:
            self.last_thumb = th
            self.last_kept_t = now
        return keep, changed, score


# ─────────────────────────────────────────────────────────────────────────────
#  3. Snapshots, settle polling, and before/after verification
# ─────────────────────────────────────────────────────────────────────────────
def _snaps_dir() -> Path:
    try:
        from core.paths import data_dir
        d = data_dir() / "screen_verify" / "snaps"
    except Exception:
        d = Path(__file__).resolve().parent.parent / "logs" / "screen_verify"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _prune_snaps() -> None:
    try:
        d = _snaps_dir()
        files = sorted(d.glob("*.jpg"), key=lambda p: p.stat().st_mtime, reverse=True)
        for old in files[MAX_SAVED_SNAPS:]:
            old.unlink(missing_ok=True)
    except Exception:
        pass


def _foreground_info() -> tuple[str, int]:
    """Return (window_title, pid) for the active foreground window (best effort)."""
    if platform.system() == "Windows":
        try:
            import ctypes
            u32 = ctypes.windll.user32
            hwnd = u32.GetForegroundWindow()
            if not hwnd:
                return "", 0
            length = u32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(max(1, length + 1))
            u32.GetWindowTextW(hwnd, buf, length + 1)
            pid = ctypes.c_ulong(0)
            u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            return buf.value.strip(), int(pid.value)
        except Exception:
            return "", 0
    try:
        from core import screenview
        v = screenview.look()
        return str(getattr(v, "title", "") or ""), int(getattr(v, "pid", 0) or 0)
    except Exception:
        return "", 0


def _open_mss():
    import mss
    cls = getattr(mss, "MSS", None) or mss.mss
    return cls()


def list_monitors() -> list[dict[str, Any]]:
    """Return every connected physical monitor (1-based index, matching mss)."""
    try:
        with _open_mss() as sct:
            raw = list(sct.monitors)
            out: list[dict[str, Any]] = []
            for idx, m in enumerate(raw[1:], start=1):
                out.append({
                    "index": idx,
                    "left": int(m.get("left", 0)),
                    "top": int(m.get("top", 0)),
                    "width": int(m.get("width", 0)),
                    "height": int(m.get("height", 0)),
                    "is_primary": bool(m.get("is_primary", False)),
                    "name": str(m.get("name") or f"Monitor {idx}"),
                })
            if out:
                return out
            if raw:
                m = raw[0]
                return [{
                    "index": 1,
                    "left": int(m.get("left", 0)),
                    "top": int(m.get("top", 0)),
                    "width": int(m.get("width", 0)),
                    "height": int(m.get("height", 0)),
                    "is_primary": True,
                    "name": "Monitor 1",
                }]
    except Exception:
        pass
    return []


def virtual_rect() -> dict[str, int]:
    """Combined bounding rectangle spanning ALL monitors."""
    try:
        with _open_mss() as sct:
            m = sct.monitors[0]
            return {
                "left": int(m.get("left", 0)),
                "top": int(m.get("top", 0)),
                "width": int(m.get("width", 0)),
                "height": int(m.get("height", 0)),
            }
    except Exception:
        return {"left": 0, "top": 0, "width": 0, "height": 0}


def monitor_for_point(x: int, y: int) -> int:
    """Return 1-based monitor index containing virtual-desktop point (x, y), or 0."""
    for m in list_monitors():
        if m["left"] <= x < m["left"] + m["width"] and m["top"] <= y < m["top"] + m["height"]:
            return int(m["index"])
    return 0


def foreground_info() -> tuple[str, int]:
    """Public helper returning (window_title, pid) for the active foreground window."""
    return _foreground_info()


def is_self_window(pid: int = 0, title: str = "") -> bool:
    """True if the given window/process belongs to JARVIS itself."""
    if pid > 0:
        if pid == os.getpid():
            return True
        try:
            import psutil
            me = psutil.Process(os.getpid())
            self_pids = {me.pid}
            try:
                self_pids.update(c.pid for c in me.children(recursive=True))
            except Exception:
                pass
            if pid in self_pids:
                return True
        except Exception:
            pass
    tl = (title or "").strip().lower()
    if tl and ("jarvis" in tl and ("mark lx" in tl or "mark 60" in tl or "personal ai" in tl)):
        return True
    return False


def ensure_app_focused(app_name: str, wait_s: float = 1.2) -> tuple[bool, str, int, str]:
    """Check that `app_name` is actually open, bring it to the front, and verify.

    Returns (ok, window_title, pid, detail).
    Never claims success without reading back the real foreground window!
    """
    target = (app_name or "").strip()
    if not target:
        wt, wp = _foreground_info()
        return True, wt, wp, "no target app requested"

    # Already focused?
    wt, wp = _foreground_info()
    low_t = target.lower()
    if wt and low_t in wt.lower() and not is_self_window(wp, wt):
        return True, wt, wp, f"'{wt}' is already focused"

    # Check if the app is running via core.appidentity
    matches = []
    try:
        from core import appidentity
        matches = appidentity.running(target, include_self=False)
    except Exception:
        matches = []

    if not matches:
        # Also scan visible top-level windows by title (catches renamed/hosted apps like Windows Terminal)
        win_found = _find_window_by_title(target)
        if not win_found:
            return (
                False,
                wt,
                wp,
                f"'{target}' is not open — open it first with open_app before sending actions to it",
            )
        hwnd, wtitle, wpid = win_found
        _raise_hwnd_windows(hwnd)
        deadline = time.monotonic() + max(0.3, float(wait_s))
        while time.monotonic() < deadline:
            time.sleep(0.1)
            cwt, cwp = _foreground_info()
            if (cwt and low_t in cwt.lower()) or (wpid > 0 and cwp == wpid):
                return True, cwt, cwp, f"focused '{cwt}'"
        cwt, cwp = _foreground_info()
        return False, cwt, cwp, f"could not focus '{target}' (still focused: '{cwt or 'unknown'}')"

    # Try taskbar / appidentity focus on matching candidates
    if platform.system() == "Windows":
        try:
            from core import screenact
            raised = screenact._from_taskbar(target)
            if raised is not None and getattr(raised, "ok", False):
                time.sleep(0.15)
                cwt, cwp = _foreground_info()
                if not is_self_window(cwp, cwt):
                    return True, cwt, cwp, f"focused '{cwt}' via taskbar"
        except Exception:
            pass

    for candidate in matches[:8]:
        try:
            from core import appidentity
            if appidentity.focus(candidate):
                deadline = time.monotonic() + max(0.3, float(wait_s))
                while time.monotonic() < deadline:
                    time.sleep(0.1)
                    cwt, cwp = _foreground_info()
                    if (
                        cwp == getattr(candidate, "pid", -1)
                        or (cwt and low_t in cwt.lower())
                        or (cwt and not is_self_window(cwp, cwt) and getattr(candidate, "label", "").lower() in cwt.lower())
                    ):
                        return True, cwt, cwp, f"focused '{cwt or candidate.label}'"
        except Exception:
            continue

    cwt, cwp = _foreground_info()
    return (
        False,
        cwt,
        cwp,
        f"'{target}' is running but could not be brought to the front (currently focused: '{cwt or 'unknown'}')",
    )


def _find_window_by_title(fragment: str) -> tuple[int, str, int] | None:
    if platform.system() != "Windows":
        return None
    frag = (fragment or "").strip().lower()
    if not frag:
        return None
    try:
        import ctypes
        from ctypes import wintypes

        u32 = ctypes.windll.user32
        found: list[tuple[int, str, int]] = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def _cb(hwnd, _lp):
            if not u32.IsWindowVisible(hwnd):
                return True
            ln = u32.GetWindowTextLengthW(hwnd)
            if ln <= 0:
                return True
            buf = ctypes.create_unicode_buffer(ln + 1)
            u32.GetWindowTextW(hwnd, buf, ln + 1)
            title = buf.value.strip()
            if title and frag in title.lower():
                pid = ctypes.c_ulong(0)
                u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if not is_self_window(int(pid.value), title):
                    found.append((int(hwnd), title, int(pid.value)))
            return True

        u32.EnumWindows(_cb, 0)
        return found[0] if found else None
    except Exception:
        return None


def _raise_hwnd_windows(hwnd: int) -> None:
    if platform.system() != "Windows" or not hwnd:
        return
    try:
        import ctypes
        u32 = ctypes.windll.user32
        if u32.IsIconic(hwnd):
            u32.ShowWindow(hwnd, 9)  # SW_RESTORE
        u32.SetForegroundWindow(hwnd)
    except Exception:
        pass


def _capture_screen_pil(all_monitors: bool = True):
    """Capture ALL monitors combined (`sct.monitors[0]`) as a PIL Image."""
    try:
        from PIL import Image
        with _open_mss() as sct:
            mon = sct.monitors[0] if all_monitors else (sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0])
            raw = sct.grab(mon)
            return Image.frombytes("RGB", raw.size, raw.rgb)
    except Exception:
        pass
    try:
        from PIL import ImageGrab
        return ImageGrab.grab(all_screens=all_monitors)
    except TypeError:
        try:
            from PIL import ImageGrab
            return ImageGrab.grab()
        except Exception:
            return None
    except Exception:
        return None


def _capture_all_with_thumbs() -> tuple[Any, dict[int, Any], dict[str, int]]:
    """Capture the full virtual desktop AND one grayscale thumbnail per monitor."""
    vrect = {"left": 0, "top": 0, "width": 0, "height": 0}
    try:
        from PIL import Image
        with _open_mss() as sct:
            mons = list(sct.monitors)
            v = mons[0]
            vrect = {
                "left": int(v.get("left", 0)),
                "top": int(v.get("top", 0)),
                "width": int(v.get("width", 0)),
                "height": int(v.get("height", 0)),
            }
            raw_all = sct.grab(v)
            img = Image.frombytes("RGB", raw_all.size, raw_all.rgb)
            per_mon: dict[int, Any] = {}
            vl, vt = vrect["left"], vrect["top"]
            for idx, m in enumerate(mons[1:], start=1):
                x0 = max(0, int(m.get("left", 0)) - vl)
                y0 = max(0, int(m.get("top", 0)) - vt)
                x1 = min(img.width, x0 + int(m.get("width", 0)))
                y1 = min(img.height, y0 + int(m.get("height", 0)))
                if x1 > x0 and y1 > y0:
                    per_mon[idx] = thumbnail(img.crop((x0, y0, x1, y1)))
            return img, per_mon, vrect
    except Exception:
        pass
    img = _capture_screen_pil(all_monitors=True)
    return img, {}, vrect


def _save_preview(img, label: str) -> str:
    if img is None:
        return ""
    try:
        from PIL import Image
        w, h = img.size
        long_edge = max(w, h)
        cap = 1920 if (w > 2200) else 1280
        if long_edge > cap:
            scale = float(cap) / long_edge
            img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.Resampling.BILINEAR)
        if img.mode != "RGB":
            img = img.convert("RGB")
        name = f"{time.strftime('%Y%m%d_%H%M%S')}_{label}_{uuid.uuid4().hex[:6]}.jpg"
        out = _snaps_dir() / name
        img.save(out, format="JPEG", quality=74)
        _prune_snaps()
        return str(out)
    except Exception:
        return ""


@dataclass
class Snapshot:
    timestamp: float
    window_title: str = ""
    pid: int = 0
    thumb: Any = None
    image_path: str = ""
    control_count: int = 0
    size: tuple[int, int] = (0, 0)
    source: str = ""  # "screen" | "synthetic" | "unavailable"
    monitor_thumbs: dict[int, Any] = field(default_factory=dict)
    monitor_count: int = 1
    virtual_origin: tuple[int, int] = (0, 0)


@dataclass
class StepRecord:
    step_id: str
    tool: str
    action: str
    goal: str
    before_title: str
    after_title: str
    before_path: str
    after_path: str
    diff_score: float
    changed_share: float
    screen_changed: bool
    window_changed: bool
    verified: bool
    reason: str
    timestamp: float = field(default_factory=time.time)
    changed_monitors: list[int] = field(default_factory=list)
    monitor_count: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def snapshot(label: str = "snap", save_image: bool = False, include_tree: bool = False,
             image=None, window_title: str | None = None, pid: int | None = None) -> Snapshot:
    """Capture a lightweight before/after snapshot spanning ALL connected monitors."""
    now = time.time()
    if window_title is None or pid is None:
        wt, wp = _foreground_info()
        window_title = wt if window_title is None else window_title
        pid = wp if pid is None else pid

    mon_thumbs: dict[int, Any] = {}
    origin = (0, 0)
    if image is not None:
        source = "synthetic"
        img = image
    else:
        source = "screen"
        img, mon_thumbs, vrect = _capture_all_with_thumbs()
        origin = (vrect.get("left", 0), vrect.get("top", 0))

    th = None
    path = ""
    size = (0, 0)
    if img is not None:
        size = (img.width, img.height)
        try:
            th = thumbnail(img)
        except Exception:
            th = None
        if save_image:
            path = _save_preview(img, label)
    else:
        source = "unavailable"

    cc = 0
    if include_tree:
        try:
            from core import screenview
            v = screenview.look()
            cc = len(getattr(v, "elements", []) or [])
        except Exception:
            cc = 0

    return Snapshot(
        timestamp=now,
        window_title=str(window_title or ""),
        pid=int(pid or 0),
        thumb=th,
        image_path=path,
        control_count=cc,
        size=size,
        source=source,
        monitor_thumbs=mon_thumbs,
        monitor_count=max(1, len(mon_thumbs)),
        virtual_origin=origin,
    )


def _pair_diff(before: Snapshot, after: Snapshot, threshold: float = DEFAULT_DIFF_THRESHOLD) -> tuple[float, list[int]]:
    """Return (best_diff_score, changed_monitor_indices) across ALL monitors."""
    best = diff_score(before.thumb, after.thumb) if (before.thumb is not None and after.thumb is not None) else 0.0
    changed_mons: list[int] = []
    if before.monitor_thumbs and after.monitor_thumbs:
        for idx in sorted(set(before.monitor_thumbs.keys()) & set(after.monitor_thumbs.keys())):
            ms = diff_score(before.monitor_thumbs[idx], after.monitor_thumbs[idx])
            if ms > best:
                best = ms
            if ms >= threshold:
                changed_mons.append(idx)
    return best, changed_mons


def wait_for_change(before: Snapshot, timeout_s: float = 2.5, poll_s: float = 0.2,
                    threshold: float = DEFAULT_DIFF_THRESHOLD,
                    save_image: bool = False, label: str = "after") -> tuple[Snapshot, float]:
    """Poll until ANY monitor visually changes or active window switches, or timeout."""
    deadline = time.monotonic() + max(0.2, float(timeout_s))
    best_snap = before
    best_score = 0.0
    while True:
        cur = snapshot(label=label, save_image=False)
        sc, ch_mons = _pair_diff(before, cur, threshold=threshold)
        win_changed = bool(cur.window_title and cur.window_title != before.window_title) or (
            cur.pid > 0 and before.pid > 0 and cur.pid != before.pid
        )
        if sc >= best_score:
            best_snap = cur
            best_score = sc
        if sc >= threshold or ch_mons or win_changed:
            if save_image:
                best_snap = snapshot(label=label, save_image=True)
                best_score, _ = _pair_diff(before, best_snap, threshold=threshold)
            return best_snap, best_score
        if time.monotonic() >= deadline:
            if save_image:
                best_snap = snapshot(label=label, save_image=True)
                best_score, _ = _pair_diff(before, best_snap, threshold=threshold)
            return best_snap, best_score
        time.sleep(poll_s)


def compare(before: Snapshot, after: Snapshot, *, tool: str = "screen", action: str = "step",
            goal: str = "", expect_window: str = "",
            threshold: float = DEFAULT_DIFF_THRESHOLD) -> StepRecord:
    """Compare before/after snapshots across ALL monitors and return a StepRecord."""
    if before.thumb is not None and after.thumb is not None:
        raw_score, changed_mons = _pair_diff(before, after, threshold=threshold)
        score = round(raw_score, 2)
        share = round(changed_share(before.thumb, after.thumb), 3)
        scr_changed = score >= threshold or bool(changed_mons)
    else:
        score = 0.0
        share = 0.0
        changed_mons = []
        scr_changed = False

    mon_count = max(before.monitor_count, after.monitor_count, 1)
    win_changed = bool(
        (after.window_title and after.window_title != before.window_title)
        or (after.pid > 0 and before.pid > 0 and after.pid != before.pid)
    )

    exp = (expect_window or "").strip().lower()
    if exp:
        matched = exp in (after.window_title or "").lower()
        verified = matched
        reason = (
            f"target window '{expect_window}' is active (diff={score})"
            if matched
            else f"expected window '{expect_window}' not in front (active='{after.window_title or 'unknown'}', diff={score})"
        )
    elif scr_changed or win_changed:
        verified = True
        parts = []
        if win_changed:
            parts.append(f"window changed to '{after.window_title or 'new window'}'")
        if scr_changed:
            if changed_mons:
                mon_lbl = ",".join(str(m) for m in changed_mons)
                parts.append(f"monitor {mon_lbl} changed (diff={score}, {round(share * 100)}% virtual)")
            else:
                parts.append(f"screen changed (diff={score}, {round(share * 100)}% pixels)")
        reason = "; ".join(parts)
    else:
        verified = False
        reason = (
            f"no visible screen or window change on any of {mon_count} monitor(s) "
            f"after {action} (diff={score}). Verify the target app is open/focused and try again."
        )

    rec = StepRecord(
        step_id=uuid.uuid4().hex[:8],
        tool=tool,
        action=action,
        goal=goal[:160],
        before_title=before.window_title[:120],
        after_title=after.window_title[:120],
        before_path=before.image_path,
        after_path=after.image_path,
        diff_score=score,
        changed_share=share,
        screen_changed=scr_changed,
        window_changed=win_changed,
        verified=verified,
        reason=reason,
        changed_monitors=changed_mons,
        monitor_count=mon_count,
    )
    record_step(rec)
    return rec


def record_step(rec: StepRecord | dict[str, Any]) -> None:
    d = rec.to_dict() if isinstance(rec, StepRecord) else dict(rec)
    with _journal_lock:
        _recent.appendleft(d)


def recent_steps(limit: int = 10) -> list[dict[str, Any]]:
    with _journal_lock:
        return list(_recent)[: max(1, int(limit))]


def find_step(step_id: str) -> dict[str, Any] | None:
    sid = (step_id or "").strip()
    with _journal_lock:
        if not sid:
            return _recent[0] if _recent else None
        for item in _recent:
            if item.get("step_id") == sid:
                return dict(item)
    return None


def show_step_images(player, rec: StepRecord | dict[str, Any]) -> bool:
    """Display a step's BEFORE and AFTER screenshots together in the HUD gallery."""
    if player is None or not hasattr(player, "show_images"):
        return False
    d = rec.to_dict() if isinstance(rec, StepRecord) else dict(rec or {})
    items = []
    bp = d.get("before_path") or ""
    ap = d.get("after_path") or ""
    if bp and Path(bp).exists():
        items.append({
            "source": bp,
            "local_path": bp,
            "title": f"BEFORE · {d.get('action', 'step')}",
            "caption": d.get("before_title") or "Before action",
            "origin": "DISK",
        })
    if ap and Path(ap).exists():
        verdict = "VERIFIED" if d.get("verified") else "NO CHANGE"
        items.append({
            "source": ap,
            "local_path": ap,
            "title": f"AFTER · {verdict}",
            "caption": d.get("reason") or d.get("after_title") or "After action",
            "origin": "DISK",
        })
    if not items:
        return False
    try:
        player.show_images(items, title=f"STEP {d.get('step_id', '')} · {d.get('action', '')}")
        return True
    except Exception:
        return False


# ─────────────────────────────────────────────────────────────────────────────
#  4. Security & prompt-hygiene helpers (ported from freefall)
# ─────────────────────────────────────────────────────────────────────────────
def is_secure_role(role: str) -> bool:
    """True when an accessibility control is a password / secret input."""
    return (role or "").strip().lower() in SECURE_ROLES


def plain_note(text: str) -> str:
    """Sanitize a user note or window label so it cannot inject prompt markers."""
    out = " ".join(str(text or "").split())
    while True:
        cleaned = " ".join(_NOTE_MARKERS.sub(" ", out).split())
        if cleaned == out:
            return cleaned
        out = cleaned


# ─────────────────────────────────────────────────────────────────────────────
#  5. Per-app notes (capped owner-only JSON, matches freefall/app_notes.py)
# ─────────────────────────────────────────────────────────────────────────────
MAX_NOTE_APPS = 10
MAX_NOTE_LINES = 5
MAX_NOTE_CHARS = 200


class AppNotes:
    """Persistent short user instructions scoped to individual apps."""

    def __init__(self, path: Path | None = None):
        if path is None:
            try:
                from core.paths import data_dir
                d = data_dir() / "screen_verify"
            except Exception:
                d = Path.home() / ".jarvis"
            d.mkdir(parents=True, exist_ok=True)
            path = d / "app_notes.json"
        self.path = Path(path)
        self._lock = threading.Lock()

    @staticmethod
    def _key(name: str) -> str:
        k = (name or "").strip().lower()
        for suf in (".exe", ".app"):
            k = k.removesuffix(suf)
        return k.strip()

    def _read(self) -> dict[str, list[str]]:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            apps = raw.get("apps") if isinstance(raw, dict) else {}
            if not isinstance(apps, dict):
                return {}
            out: dict[str, list[str]] = {}
            for k, lines in apps.items():
                if len(out) >= MAX_NOTE_APPS or not isinstance(lines, list):
                    continue
                clean_k = self._key(str(k))
                clean_lines = [plain_note(str(x))[:MAX_NOTE_CHARS] for x in lines if plain_note(str(x))]
                if clean_k and clean_lines:
                    out[clean_k] = clean_lines[:MAX_NOTE_LINES]
            return out
        except Exception:
            return {}

    def _write(self, apps: dict[str, list[str]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"version": 1, "apps": apps}, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def add(self, app: str, note: str) -> list[str]:
        key = self._key(app)
        clean = plain_note(note)[:MAX_NOTE_CHARS]
        if not key or not clean:
            raise ValueError("app name and note text are required")
        with self._lock:
            apps = self._read()
            if key not in apps and len(apps) >= MAX_NOTE_APPS:
                raise ValueError(f"maximum of {MAX_NOTE_APPS} apps reached")
            cur = apps.setdefault(key, [])
            if clean not in cur:
                if len(cur) >= MAX_NOTE_LINES:
                    cur.pop(0)
                cur.append(clean)
            self._write(apps)
            return list(cur)

    def get(self, app: str) -> list[str]:
        key = self._key(app)
        with self._lock:
            return list(self._read().get(key, []))

    def clear(self, app: str) -> bool:
        key = self._key(app)
        with self._lock:
            apps = self._read()
            if key not in apps:
                return False
            del apps[key]
            self._write(apps)
            return True

    def all(self) -> dict[str, list[str]]:
        with self._lock:
            return self._read()
