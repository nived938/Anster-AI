#computer_control.py
import io
import json
import platform
import re
import string
import subprocess
import sys

if platform.system() == "Windows":
    _WIN_HIDE: dict = {"creationflags": subprocess.CREATE_NO_WINDOW}
else:
    _WIN_HIDE: dict = {}
import time
import random
from pathlib import Path

from core import appidentity, outcome
from core.lazyimport import LazyModule, installed

# pyautogui and pyperclip are imported on first USE, not at launch — see
# core/lazyimport.py for why and for what stays the same. The flags still mean
# "is it installed?" and still answer without importing anything.
_PYAUTOGUI = installed("pyautogui")
_PYPERCLIP = installed("pyperclip")


def _configure_pyautogui(module) -> None:
    """Settings that used to sit beside the import, run once when it happens."""
    module.FAILSAFE = True
    module.PAUSE    = 0.05


pyautogui = LazyModule("pyautogui", _configure_pyautogui)
pyperclip = LazyModule("pyperclip")

def _base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


_BASE         = _base_dir()
_CONFIG_PATH  = _BASE / "config" / "api_keys.json"
_MEMORY_PATH  = _BASE / "memory" / "long_term.json"

def _load_config() -> dict:
    try:
        return json.loads(_CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _platform_os() -> str:
    return {"Windows": "windows", "Darwin": "mac", "Linux": "linux"}.get(
        platform.system(), "linux"
    )

def _get_os() -> str:
    return _load_config().get("os_system", _platform_os()).lower()


def _get_api_key() -> str:
    return _load_config().get("gemini_api_key", "")

_SAFE_SCREENSHOT_ROOTS = (
    Path.home(),
)

def _safe_screenshot_path(requested: str | None) -> Path:
    fallback = Path.home() / "Desktop" / "jarvis_screenshot.png"
    if not requested:
        return fallback
    try:
        p = Path(requested).expanduser().resolve()
        for root in _SAFE_SCREENSHOT_ROOTS:
            if p.is_relative_to(root.resolve()):
                p.parent.mkdir(parents=True, exist_ok=True)
                return p
    except Exception:
        pass
    return fallback

def _require_pyautogui():
    """Refuse early, with the sentence that says what to install.

    The import itself is the module `__getattr__`'s job; this stays exactly
    what it was — the check that turns a missing optional dependency into an
    instruction rather than a traceback.
    """
    if not _PYAUTOGUI:
        raise RuntimeError("PyAutoGUI not installed. Run: pip install pyautogui")


def _require_pyperclip() -> bool:
    """Is the clipboard usable? Returns a bool rather than raising, because
    every caller already has a hotkey fallback written for the case where it
    is not — turning that into an exception would break the path built to
    survive it."""
    return _PYPERCLIP

_FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Drew", "Quinn",
    "Avery", "Blake", "Cameron", "Dakota", "Emerson", "Finley", "Harper",
]
_LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Wilson", "Moore", "Taylor", "Anderson", "Thomas", "Jackson",
]
_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "proton.me", "mail.com"]


def _random_data(data_type: str) -> str:
    dt = data_type.lower().strip()

    if dt == "first_name":
        return random.choice(_FIRST_NAMES)

    if dt == "last_name":
        return random.choice(_LAST_NAMES)

    if dt == "name":
        return f"{random.choice(_FIRST_NAMES)} {random.choice(_LAST_NAMES)}"

    if dt == "email":
        first = random.choice(_FIRST_NAMES).lower()
        last  = random.choice(_LAST_NAMES).lower()
        num   = random.randint(10, 999)
        return f"{first}.{last}{num}@{random.choice(_DOMAINS)}"

    if dt == "username":
        return f"{random.choice(_FIRST_NAMES).lower()}{random.randint(100, 9999)}"

    if dt == "password":
        chars = string.ascii_letters + string.digits + "!@#$%"
        raw   = (
            random.choice(string.ascii_uppercase)
            + random.choice(string.digits)
            + random.choice("!@#$%")
            + "".join(random.choices(chars, k=9))
        )
        return "".join(random.sample(raw, len(raw)))

    if dt == "phone":
        return f"+1{random.randint(200,999)}{random.randint(1_000_000, 9_999_999)}"

    if dt == "birthday":
        y = random.randint(1980, 2000)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        return f"{m:02d}/{d:02d}/{y}"

    if dt == "address":
        num    = random.randint(100, 9999)
        street = random.choice(["Main St", "Oak Ave", "Park Blvd", "Elm St", "Cedar Ln"])
        return f"{num} {street}"

    if dt == "zip_code":
        return str(random.randint(10000, 99999))

    if dt == "city":
        return random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"])

    return f"random_{data_type}_{random.randint(1000, 9999)}"

def _user_profile() -> dict:
    """Read identity fields from long-term memory."""
    try:
        if _MEMORY_PATH.exists():
            data     = json.loads(_MEMORY_PATH.read_text(encoding="utf-8"))
            identity = data.get("identity", {})
            return {k: v.get("value", "") for k, v in identity.items()}
    except Exception:
        pass
    return {}

def _type(text: str, interval: float = 0.03) -> str:
    _require_pyautogui()
    time.sleep(0.3)
    pyautogui.typewrite(text, interval=interval)
    return f"Typed: {text[:60]}{'…' if len(text) > 60 else ''}"


def _smart_type(text: str, clear_first: bool = True) -> str:
    _require_pyautogui()
    if clear_first:
        _clear_field()
        time.sleep(0.1)

    if len(text) > 20 and _require_pyperclip():
        pyperclip.copy(text)
        time.sleep(0.1)
        paste_key = "command" if _get_os() == "mac" else "ctrl"
        pyautogui.hotkey(paste_key, "v")
        return f"Smart-typed (clipboard): {text[:60]}{'…' if len(text) > 60 else ''}"

    pyautogui.typewrite(text, interval=0.04)
    return f"Smart-typed: {text[:60]}{'…' if len(text) > 60 else ''}"


def _click(x=None, y=None, button: str = "left", clicks: int = 1) -> str:
    _require_pyautogui()
    if x is not None and y is not None:
        pyautogui.click(x, y, button=button, clicks=clicks)
        return f"{'Double-c' if clicks == 2 else 'C'}licked ({x}, {y}) [{button}]"
    pyautogui.click(button=button, clicks=clicks)
    return f"Clicked at current position [{button}]"


def _hotkey(*keys) -> str:
    _require_pyautogui()
    pyautogui.hotkey(*keys)
    return f"Hotkey: {'+'.join(keys)}"


def _press(key: str) -> str:
    _require_pyautogui()
    pyautogui.press(key)
    return f"Pressed: {key}"


def _scroll(direction: str = "down", amount: int = 3) -> str:
    _require_pyautogui()
    vertical   = direction in ("up", "down")
    amount     = max(1, min(60, abs(int(amount))))
    # `amount` is wheel notches. pyautogui counts 1/120 of a notch on Windows and
    # whole notches elsewhere, so "scroll 3" moved the page by nothing on Windows.
    units      = amount * 120 if sys.platform == "win32" else amount
    clicks     = units if direction in ("up", "right") else -units
    pyautogui.scroll(clicks) if vertical else pyautogui.hscroll(clicks)
    return f"Scrolled {direction} ×{amount}"


def _move(x: int, y: int, duration: float = 0.3) -> str:
    _require_pyautogui()
    pyautogui.moveTo(x, y, duration=duration)
    return f"Mouse → ({x}, {y})"


def _drag(x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> str:
    _require_pyautogui()
    pyautogui.moveTo(x1, y1, duration=0.2)
    pyautogui.dragTo(x2, y2, duration=duration, button="left")
    return f"Dragged ({x1},{y1}) → ({x2},{y2})"


def _clipboard_get() -> str:
    if _require_pyperclip():
        return pyperclip.paste()
    _hotkey("ctrl", "c")
    time.sleep(0.2)
    return "(copied — pyperclip unavailable for read)"


def _clipboard_paste(text: str) -> str:
    if _require_pyperclip():
        pyperclip.copy(text)
        time.sleep(0.1)
        _require_pyautogui()
        paste_key = "command" if _get_os() == "mac" else "ctrl"
        pyautogui.hotkey(paste_key, "v")
        return f"Pasted: {text[:60]}{'…' if len(text) > 60 else ''}"
    return "pyperclip not available"


def _screenshot(save_path: str | None = None) -> str:
    from core import screen_verify
    path = _safe_screenshot_path(save_path)
    img = screen_verify._capture_screen_pil(all_monitors=True)
    if img is None:
        _require_pyautogui()
        img = pyautogui.screenshot()
    img.save(str(path))
    mons = screen_verify.list_monitors()
    return outcome.done(
        "computer_control",
        action="screenshot",
        path=str(path),
        size=f"{img.width}x{img.height}",
        monitors=max(1, len(mons)),
        verified=True,
    )


def _clear_field() -> str:
    _require_pyautogui()
    select_key = "command" if _get_os() == "mac" else "ctrl"
    pyautogui.hotkey(select_key, "a")
    time.sleep(0.1)
    pyautogui.press("delete")
    return "Field cleared"

def _focus_window(title: str) -> str:
    from core import screen_verify
    target = (title or "").strip()
    if not target:
        return outcome.failed("computer_control", "no window or app name given to focus")
    ok, cwt, _cwp, detail = screen_verify.ensure_app_focused(target)
    if ok:
        mon = 0
        try:
            mons = screen_verify.list_monitors()
            mon = len(mons)
        except Exception:
            mon = 1
        return outcome.done(
            "computer_control",
            action="focus_window",
            window=cwt or target,
            detail=detail,
            monitors=max(1, mon),
            verified=True,
        )
    return outcome.failed("computer_control", detail, target=target, focused_now=cwt or "unknown")

def _close_app(app_name: str, confirmed_index: int | None = None) -> str:
    """Close the application the user named — that one, and never this one.

    THE BUG THIS REPLACES
        `computer_settings.close_app` was two lines:

            if _OS == "Darwin": pyautogui.hotkey("command", "q")
            else:               pyautogui.hotkey("alt", "f4")

        No target. It sent Alt+F4 to whatever window had focus, and while
        somebody is talking to the assistant the window with focus is very
        often the assistant — which is why people reported that asking it to
        close an app closed JARVIS itself. It also returned nothing at all, so
        the model announced a success it had no information about.

        The keystroke is not fixable by aiming it better. "The focused window"
        is the wrong idea: the user named an application, so the application is
        what should be found and asked to close.

    HOW THIS ONE BEHAVES
        * The name is matched against what is actually RUNNING — no list of
          applications, so anything on any machine in any country works.
        * The assistant's own process tree is never a candidate. When the only
          thing matching is the assistant, that is said out loud rather than
          obeyed.
        * Two equally good matches is a question, not a coin toss. Closing the
          wrong window loses somebody's unsaved work.
        * It asks politely — WM_CLOSE on Windows, SIGTERM elsewhere — so an
          application with unsaved changes gets to say so, and it NEVER
          escalates to a kill.
        * It then checks whether the process is gone, and answers `done` only
          if it is.
    """
    app_name = (app_name or "").strip()
    if not app_name:
        return outcome.failed("close_app", "no application name was given")

    if not appidentity._PSUTIL:
        return outcome.failed(
            "close_app",
            "psutil is not installed, so running applications cannot be found "
            "- run: pip install psutil",
            app=app_name,
        )

    matches = appidentity.running(app_name)

    if not matches:
        # Nothing, or nothing that is not us. Telling those two apart matters:
        # "it is not running" and "the only thing by that name is me" need
        # completely different sentences.
        including_self = appidentity.running(app_name, include_self=True)
        if any(m.is_self for m in including_self):
            return outcome.failed(
                "close_app",
                "the only thing matching that name is the assistant itself, "
                "and it will not close itself - if the user really wants the "
                "assistant closed they should close its window themselves",
                app=app_name,
            )
        return outcome.failed(
            "close_app",
            "no running application matches that name - it may already be "
            "closed, or be running under a different name",
            app=app_name,
        )

    # Group by process NAME, because twenty `opera.exe` are one application
    # with nineteen helpers, not twenty applications — and closing "Opera"
    # means all of them. `matches` is already best-first, so insertion order
    # here ranks the groups.
    by_name: dict[str, list] = {}
    for match in matches:
        by_name.setdefault(match.label, []).append(match)

    ranked = list(by_name.items())          # [(name, [matches...]), ...]
    target_name, group = ranked[0]

    # Two DIFFERENT applications that answer equally well is a question, not a
    # coin toss. Only when they tie: "discord" beating "discordcanary" on an
    # exact match is a clear winner and interrupting the user to confirm it
    # would be the assistant refusing to do an unambiguous thing.
    if len(ranked) > 1 and not confirmed_index:
        best_score = group[0].score
        tied = [name for name, ms in ranked if ms[0].score == best_score]
        if len(tied) > 1:
            return outcome.ask(
                "close_app",
                f"more than one application matches '{app_name}' equally well: "
                f"{', '.join(tied[:4])} - which one should be closed?",
                app=app_name, candidates=len(tied),
            )
        print(f"[ComputerControl] close_app: '{app_name}' -> {target_name} "
              f"(also matched: {', '.join(n for n, _ in ranked[1:5])})")

    closed, still_open, reason = 0, 0, ""
    for match in group:
        gone, detail = appidentity.request_close(match)
        if gone:
            closed += 1
        else:
            still_open += 1
            reason = reason or detail

    if closed and not still_open:
        return outcome.done(
            "close_app", app=app_name, closed=target_name,
            processes=closed, verified=True,
        )

    if closed and still_open:
        # Partly gone. Common and benign for multi-process applications: the
        # window is shut and a background helper is taking its time. Said as
        # `unverified` because that is exactly what it is.
        return outcome.unverified(
            "close_app",
            f"{closed} of {closed + still_open} processes closed; the rest are "
            f"still running - {reason}",
            app=app_name, closed=target_name,
        )

    return outcome.failed(
        "close_app", reason or "the application did not close",
        app=app_name, matched=target_name,
    )


def _screen_find(description: str) -> tuple[int, int] | None:
    api_key = _get_api_key()
    if not api_key:
        print("[ComputerControl] ⚠️ No API key for screen_find")
        return None

    try:
        from google.genai import types as gtypes
        from core import gemini, screen_verify

        img = screen_verify._capture_screen_pil(all_monitors=True)
        vrect = screen_verify.virtual_rect()
        mons = screen_verify.list_monitors()
        if img is None:
            _require_pyautogui()
            w, h = pyautogui.size()
            img = pyautogui.screenshot()
            vrect = {"left": 0, "top": 0, "width": w, "height": h}
        else:
            w, h = img.width, img.height

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        image_bytes = buf.getvalue()

        mon_desc = "; ".join(
            f"M{m['index']}: {m['width']}x{m['height']} at ({m['left']},{m['top']})"
            f"{' PRIMARY' if m.get('is_primary') else ''}"
            for m in mons
        ) or f"1 screen: {w}x{h}"

        prompt = (
            f"This combined screenshot spans ALL connected monitors ({w}x{h} px total; {mon_desc}). "
            f"Locate the UI element described as: '{description}'. "
            f"Reply with ONLY the center coordinates inside this image as: x,y "
            f"If the element is not visible on ANY monitor, reply: NOT_FOUND"
        )

        response = gemini.call(
            [gtypes.Part.from_bytes(data=image_bytes, mime_type="image/png"), prompt],
            tier=gemini.FAST, timeout_ms=20_000,
        )
        if response is None:
            return None

        text = (response.text or "").strip()
        if "NOT_FOUND" in text.upper():
            return None

        match = re.search(r"(\d+)\s*,\s*(\d+)", text)
        if match:
            lx = int(match.group(1))
            ly = int(match.group(2))
            return int(vrect.get("left", 0)) + lx, int(vrect.get("top", 0)) + ly

    except Exception as e:
        print(f"[ComputerControl] ⚠️ screen_find failed: {e}")

    return None


def _run_verified_input(action: str, fn, *, target_app: str = "", label: str = "",
                        allow_self: bool = False, settle_s: float = 1.8) -> str:
    """Focus-check, lock, look-BEFORE (all monitors), act, look-AFTER (all monitors), verify."""
    from core import screen_verify

    target = (target_app or "").strip()
    if target:
        ok, wt, _wp, detail = screen_verify.ensure_app_focused(target)
        if not ok:
            return outcome.failed("computer_control", detail, action=action, app=target)
    else:
        wt, wp = screen_verify.foreground_info()
        if not allow_self and screen_verify.is_self_window(wp, wt):
            return outcome.failed(
                "computer_control",
                "JARVIS's own window currently has focus — do NOT send in-app "
                "keys or clicks blindly. Specify 'app_name' (or open the target "
                "app with open_app first) so I focus it and verify across all screens",
                action=action,
                focused_now=wt or "JARVIS",
            )

    try:
        with screen_verify.acting_lock():
            before = screen_verify.snapshot(label="cc_before", save_image=False)
            detail = fn()
            after, _ = screen_verify.wait_for_change(
                before,
                timeout_s=settle_s,
                poll_s=0.18,
                save_image=False,
                label="cc_after",
            )
            rec = screen_verify.compare(
                before,
                after,
                tool="computer_control",
                action=label or action,
                goal=target or label or action,
            )
    except screen_verify.AgentActing as exc:
        return outcome.failed("computer_control", str(exc), action=action)

    ch_mons = ",".join(str(m) for m in rec.changed_monitors) if rec.changed_monitors else ""
    if rec.verified:
        return outcome.done(
            "computer_control",
            action=action,
            result=detail,
            window=after.window_title or "unknown",
            monitors=rec.monitor_count,
            changed_monitors=ch_mons or ("window" if rec.window_changed else "all"),
            diff=rec.diff_score,
            verified=True,
        )
    return outcome.unverified(
        "computer_control",
        rec.reason,
        action=action,
        result=detail,
        window=after.window_title or "unknown",
        monitors=rec.monitor_count,
        diff=rec.diff_score,
    )

def computer_control(
    parameters: dict,
    response=None,
    player=None,
    session_memory=None,
) -> str:
    """
    Dispatch table for all computer control actions.

    parameters keys (all optional unless noted):
      action        : (required) one of the actions listed below
      text          : text to type or paste
      x, y          : screen coordinates
      button        : 'left' | 'right' (default: left)
      keys          : hotkey string, e.g. 'ctrl+c'
      key           : single key name, e.g. 'enter'
      direction     : 'up' | 'down' | 'left' | 'right'
      amount        : scroll amount (default: 3)
      seconds       : wait duration
      title         : window title fragment for focus_window
      description   : natural-language element description for screen_find/click
      type          : data type for random_data
      field         : memory field name for user_data
      clear_first   : bool, clear field before typing (default: true)
      path          : save path for screenshot (must be inside home dir)

    Actions:
      type          — type text at cursor
      smart_type    — clear field + type (clipboard-backed)
      click         — left click
      double_click  — double left click
      right_click   — right click
      move          — move mouse
      drag          — click-drag between two points
      hotkey        — key combination
      press         — single key
      scroll        — scroll the wheel
      copy          — read clipboard
      paste         — write + paste clipboard
      screenshot    — capture screen (safe path only)
      wait          — sleep N seconds
      clear_field   — select-all + delete
      focus_window  — bring window to foreground
      screen_find   — AI element finder (returns x,y)
      screen_click  — AI element finder + click
      random_data   — generate fake form data
      user_data     — pull real data from memory
    """
    params = parameters or {}
    action = params.get("action", "").lower().strip()

    if not action:
        return "No action specified for computer_control."

    if player:
        # Terminal, not the HUD: the activity log is for the conversation and
        # for problems, not a receipt for every keystroke. See
        # core/outcome.is_problem().
        print(f"[ComputerControl] {action}")

    print(f"[ComputerControl] ▶ {action}  {params}")

    target_app = str(
        params.get("app_name") or params.get("target_app") or params.get("title") or ""
    ).strip()

    try:

        if action == "type":
            txt = params.get("text", "")
            return _run_verified_input(
                "type", lambda: _type(txt),
                target_app=target_app, label=f"type({len(txt)} chars)",
            )

        if action == "smart_type":
            txt = params.get("text", "")
            cf = params.get("clear_first", True)
            return _run_verified_input(
                "smart_type", lambda: _smart_type(txt, clear_first=cf),
                target_app=target_app, label=f"smart_type({len(txt)} chars)",
            )

        if action in ("click", "left_click"):
            x, y = params.get("x"), params.get("y")
            return _run_verified_input(
                "click", lambda: _click(x, y, "left", 1),
                target_app=target_app, label=f"click({x},{y})",
                allow_self=(x is not None and y is not None),
            )

        if action == "double_click":
            x, y = params.get("x"), params.get("y")
            return _run_verified_input(
                "double_click", lambda: _click(x, y, "left", 2),
                target_app=target_app, label=f"double_click({x},{y})",
                allow_self=(x is not None and y is not None),
            )

        if action == "right_click":
            x, y = params.get("x"), params.get("y")
            return _run_verified_input(
                "right_click", lambda: _click(x, y, "right", 1),
                target_app=target_app, label=f"right_click({x},{y})",
                allow_self=(x is not None and y is not None),
            )

        if action == "move":
            return _move(int(params.get("x", 0)), int(params.get("y", 0)))

        if action == "drag":
            x1, y1 = int(params.get("x1", 0)), int(params.get("y1", 0))
            x2, y2 = int(params.get("x2", 0)), int(params.get("y2", 0))
            return _run_verified_input(
                "drag", lambda: _drag(x1, y1, x2, y2),
                target_app=target_app, label=f"drag({x1},{y1}->{x2},{y2})",
                allow_self=True,
            )

        if action == "hotkey":
            raw  = params.get("keys", "")
            keys = [k.strip() for k in raw.split("+")] if isinstance(raw, str) else list(raw)
            return _run_verified_input(
                "hotkey", lambda: _hotkey(*keys),
                target_app=target_app, label=f"hotkey({'+'.join(keys)})",
            )

        if action == "press":
            k = params.get("key", "enter")
            return _run_verified_input(
                "press", lambda: _press(k),
                target_app=target_app, label=f"press({k})",
            )

        if action == "scroll":
            direction = params.get("direction", "down")
            amount = int(params.get("amount", 3))
            return _run_verified_input(
                "scroll", lambda: _scroll(direction=direction, amount=amount),
                target_app=target_app, label=f"scroll({direction}x{amount})",
                allow_self=True,
            )

        if action == "copy":
            return _clipboard_get()

        if action == "paste":
            txt = params.get("text", "")
            return _run_verified_input(
                "paste", lambda: _clipboard_paste(txt),
                target_app=target_app, label=f"paste({len(txt)} chars)",
            )

        if action == "screenshot":
            return _screenshot(params.get("path"))

        if action == "screen_find":
            desc = params.get("description", "")
            coords = _screen_find(desc)
            if coords:
                from core import screen_verify
                mon = screen_verify.monitor_for_point(coords[0], coords[1])
                return outcome.done(
                    "computer_control",
                    action="screen_find",
                    x=coords[0],
                    y=coords[1],
                    monitor=mon,
                    description=desc,
                    verified=True,
                )
            return outcome.failed("computer_control", f"element not found on any monitor: '{desc}'")

        if action == "screen_click":
            desc = params.get("description", "")
            def _do_screen_click() -> str:
                coords = _screen_find(desc)
                if not coords:
                    raise RuntimeError(f"Element not found on any monitor: '{desc}'")
                time.sleep(0.15)
                return _click(x=coords[0], y=coords[1])
            return _run_verified_input(
                "screen_click", _do_screen_click,
                target_app=target_app, label=f"screen_click({desc[:40]})",
                allow_self=True,
            )

        if action == "wait":
            secs = float(params.get("seconds", 1.0))
            secs = min(secs, 30.0)
            time.sleep(secs)
            return f"Waited {secs}s"

        if action == "clear_field":
            return _run_verified_input(
                "clear_field", _clear_field,
                target_app=target_app, label="clear_field",
            )

        if action == "focus_window":
            return _focus_window(params.get("title", ""))

        if action in ("close_app", "close_application", "quit_app"):
            return _close_app(
                params.get("app_name") or params.get("text") or "",
                confirmed_index=params.get("confirmed"),
            )

        if action == "random_data":
            dt     = params.get("type", "name")
            result = _random_data(dt)
            print(f"[ComputerControl] 🎲 random {dt} → {result}")
            return result

        if action == "user_data":
            field   = params.get("field", "name")
            profile = _user_profile()
            value   = profile.get(field, "")
            if not value:
                value = _random_data(field)
                print(f"[ComputerControl] ⚠️ No '{field}' in memory, using random: {value}")
            return value

        return f"Unknown action: '{action}'"

    except Exception as e:
        print(f"[ComputerControl] ❌ {action}: {e}")
        return f"computer_control '{action}' failed: {e}"


# ── Tool declaration (auto-discovered by core/action_loader.py) ──────────────
TOOL = {
    "name": "computer_control",
    "description": (
        "Direct computer control with ALL-monitor look-before-and-after "
        "verification and app focus checking: type, click, hotkeys, scroll, "
        "move mouse, multi-monitor screenshots, find elements on ANY screen, "
        "and CLOSE an application. "
        "NEVER send hotkeys, typing, or clicks blindly. Always pass 'app_name' "
        "(or 'title') when targeting a specific app (e.g. 'Windows Terminal', "
        "'Code', 'Chrome') — this tool verifies the app is OPEN and brings it "
        "to the front BEFORE acting, and refuses with status=failed if it is "
        "not open or if JARVIS itself has focus. Every input action checks ALL "
        "connected monitors BEFORE and AFTER acting. "
        "Use action='close_app' with 'app_name' whenever the user asks to "
        "close, quit or exit a program. Never leave 'app_name' empty on "
        "close_app. To OPEN an application use open_app instead. "
        "Read the status the tool returns STRICTLY: 'done' means a real "
        "window or screen change was observed on at least one monitor, "
        "'unverified' means NO monitor changed — tell the user plainly and "
        "NEVER claim it worked — 'failed' means the app was not open, not "
        "focused, or the action did not run, and 'ask' means ask the user first."
    ),
    # Used in place of `description` only when a small model is on a tool
    # budget - Gemini still gets the full text. See providers/schema.py.
    "brief": (
        "Verified multi-monitor computer control: type, click, hotkeys, scroll, screenshots, screen_find/screen_click across ALL screens, focus_window, and close_app. Always pass app_name when acting inside an app."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "type | smart_type | click | double_click | right_click | hotkey | press | scroll | move | copy | paste | screenshot | wait | clear_field | focus_window | close_app | screen_find | screen_click | random_data | user_data"
            },
            "app_name": {
                "type": "STRING",
                "description": (
                    "Target application name. Required for close_app. Strongly "
                    "recommended for hotkey/type/press/click/clear_field/paste "
                    "so JARVIS checks the app is open and focuses it first "
                    "instead of acting blindly."
                )
            },
            "confirmed": {
                "type": "BOOLEAN",
                "description": (
                    "For close_app: set true only after the tool asked which "
                    "application was meant AND the user answered. Pass their "
                    "answer in 'app_name'."
                )
            },
            "text": {
                "type": "STRING",
                "description": "Text to type or paste"
            },
            "x": {
                "type": "INTEGER",
                "description": "X coordinate"
            },
            "y": {
                "type": "INTEGER",
                "description": "Y coordinate"
            },
            "keys": {
                "type": "STRING",
                "description": "Key combination e.g. 'ctrl+c'"
            },
            "key": {
                "type": "STRING",
                "description": "Single key e.g. 'enter'"
            },
            "direction": {
                "type": "STRING",
                "description": "up | down | left | right"
            },
            "amount": {
                "type": "INTEGER",
                "description": "Scroll amount (default: 3)"
            },
            "seconds": {
                "type": "NUMBER",
                "description": "Seconds to wait"
            },
            "title": {
                "type": "STRING",
                "description": "Window title for focus_window"
            },
            "description": {
                "type": "STRING",
                "description": "Element description for screen_find/screen_click"
            },
            "type": {
                "type": "STRING",
                "description": "Data type for random_data"
            },
            "field": {
                "type": "STRING",
                "description": "Field for user_data: name|email|city"
            },
            "clear_first": {
                "type": "BOOLEAN",
                "description": "Clear field before typing (default: true)"
            },
            "path": {
                "type": "STRING",
                "description": "Save path for screenshot"
            }
        },
        "required": [
            "action"
        ]
    },
    "handler": computer_control,
}
