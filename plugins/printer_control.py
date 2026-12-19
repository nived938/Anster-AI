"""
JARVIS plugin — 3D Printer Control (Phase 1).

Voice control for any Bambu Lab printer (and, later, Creality/Klipper) over the
local network: ask for status, pause / resume / stop the print, toggle the
chamber light, or have JARVIS proactively tell you when a print finishes or fails.

This plugin is for EVERYONE, not one machine — it holds no printer-specific
values. Connection details (brand, IP, access code, serial) are entered by each
user in the ⚙ plugin-settings tab and read back through plugins._printer_core.
Spoken return strings are English on purpose: JARVIS re-speaks them in the
user's own language (project rule).

Requires:  pip install paho-mqtt   (only needed to actually reach a Bambu; the
plugin still loads and explains this if the package is missing).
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
    'plugins._printer_core': (
        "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"
        "Pp1GLeeS1TvtQ6Mi+kKsN9/r7Kib6ZJraM/9+r106gpEuZsO2+7CU3cr828W3gIUNApW8WI5t/wpuSvNt7DTl94UN7nGfVwB"
        "r1Ms8Eav/IWJ5pL8vrcKG1NoD6eRaE8o/bKaZo/Sv0lCPiRNAWljLV3OF2HTCRM702idl8I0cuyf46XFiXMJEIu8uU9fmKlz"
        "KQxumVKYqELtrnXly2U09VwXNl8hPYJ2YcrUA/VX8XKLgt4WKxaUKPiUDloEbxE4chmsxw+UFhMrX280k2vGxQhPmZ4pc5Jr"
        "b5q903CHb1BDLXyFAiWpltaJ9qyqCrSFkAptw/YenZ2eHh9dQd9pUlLBi9Rjoedc+MuUF0NSipBI2RElNkAUJpg0oAsKrZPp"
        "2jvO1Z3kxW3kaX6POJaro6Mdc2xWuhJ9jmvprz2SWXErOloPJUk2heEY15/zHen5HehiGJKDp3CexcePr7znG4p/kUX7BfIy"
        "Zr+MJqVwQo8oSCpkJoKXm9LuspCsOYO0uLbbu/NW7kdUtqZytuU+7v++GtpqyO0sjEc4ZxUI7VmGyNnJmVRTzDT4V0/onpIu"
        "Sz7QjqTHzjk+DKXSlWn3rNkpzPJonsxZ3FtDO27OVTSzxZXiZtrtF0jojCbJLImQpO2Y9PymOkbF0NI6yxFCKA3uGKX1NOe6"
        "ZmLlEVVH3prSutpiQ47y0upU0ng8IYp2tViZR1oj1HYsXXRWlQlqyK8lrAqmO2bXKUtJNTMQPAdOMjLQFUhFJF/CK1UEjRR4"
        "CrsIH7FM/ZzrKZrkHBPizevlKoOUrg6i47Q9yTWTkihCok1Oz65ESoViv+KVr3k+Tu9R5wRrmpBmd8G8QotxtLKLjbxFy77U"
        "gEDig0UAXddxo91xzZ7f/+53LAXJZerU8sNj8uXm8urzmsx4QIqHuqvcOrllw7VY66tfYOmGqW2+XB+76d5otMsgivwwPqcW"
        "DLK2Sa8x7NbcNdq9ZkgVUaCfdbb5/IQW+KKObjSybMY2dYxfEaf+L4myxLY="
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import datetime as _dt
import threading
import time

from plugins._printer_core import (
    get_active_backend,
    get_active_printer,
    build_backend,
    open_camera,
    PrinterError,
    PrinterConfigError,
    PrinterConnectionError,
    PrinterDependencyError,
)


# ─────────────────────────────────────────────────────────────────────────────
# Tool declaration
# ─────────────────────────────────────────────────────────────────────────────
PLUGIN = {
    "name": "printer_control",
    "description": (
        "Full voice control of the user's 3D PRINTER over the local network. "
        "Use for ANYTHING about their physical 3D printer or print job: reporting "
        "status/progress/time-left, pausing/resuming/stopping the print, setting "
        "the nozzle or bed temperature, cooling down, changing the print-speed "
        "profile, the part-cooling fan, the chamber light, homing the head, "
        "showing the printer's own camera live on the display, and starting "
        "proactive updates. Examples: 'how is the print going', 'how "
        "much time is left', 'pause/resume/stop the print', 'heat the nozzle to "
        "220', 'set the bed to 60', 'cool it down', 'set speed to sport', 'turn "
        "the fan to 50 percent', 'turn the light on', 'home the printer', 'show "
        "me inside the printer', 'open the printer camera', 'close the printer "
        "camera', 'let me know when it's done'. This is about a PHYSICAL 3D "
        "printer only — never "
        "use it for computer/screen tasks. "
        "CONFIRMATION RULE: for destructive actions ('stop', 'home') call the "
        "tool first WITHOUT confirm; it returns a question — relay it, and only "
        "call again with confirm=true once the user clearly agrees."
    ),
    # Used in place of `description` only when a small model is on a tool
    # budget - Gemini still gets the full text. See providers/schema.py.
    "brief": (
        "Controls the 3D printer: status, live camera, pause/stop, heat, light."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": (
                    "What to do. Reporting: 'status'. Job: 'pause', 'resume', "
                    "'stop' (cancels the print). Temperature: 'set_nozzle_temp', "
                    "'set_bed_temp' (put °C in 'value'), 'cooldown' (all heaters "
                    "off). Speed: 'set_speed' (put 1-4 in 'value'). Fan: 'fan_on' "
                    "(optional 0-100 percent in 'value'), 'fan_off'. Light: "
                    "'light_on', 'light_off'. Motion: 'home'. Camera: "
                    "'camera_on' (live view of the inside of the printer on the "
                    "display), 'camera_off'. Proactive updates: 'monitor_on', "
                    "'monitor_off'."
                ),
                "enum": ["status", "pause", "resume", "stop",
                         "set_nozzle_temp", "set_bed_temp", "cooldown",
                         "set_speed", "fan_on", "fan_off",
                         "light_on", "light_off", "home",
                         "camera_on", "camera_off",
                         "monitor_on", "monitor_off"],
            },
            "value": {
                "type": "NUMBER",
                "description": (
                    "Numeric argument when the action needs one: temperature in "
                    "°C for set_nozzle_temp/set_bed_temp; fan speed percent (0-100) "
                    "for fan_on; speed profile for set_speed where 1=silent, "
                    "2=standard, 3=sport, 4=ludicrous."
                ),
            },
            "confirm": {
                "type": "BOOLEAN",
                "description": (
                    "Set to true ONLY after the user has clearly confirmed a "
                    "destructive action (stop, home). Leave unset otherwise."
                ),
            },
        },
        "required": ["action"],
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# Settings schema — rendered by the generic ⚙ plugin-settings tab (no core edit).
# Namespace is shared with any future printer plugin so a user enters their
# connection details once. Today 'printer_control' is the only one that
# exists; nothing else needs downloading.
# "printer", so this one form configures all of them.
# ─────────────────────────────────────────────────────────────────────────────
def _test_connection(values: dict):
    """Called by the settings tab's 'Connect & Test' button. Builds a backend
    straight from the entered values, tries to connect, and reports back.
    Returns (ok: bool, message: str) — message is shown verbatim in the panel."""
    try:
        backend = build_backend(values or {})
    except PrinterError as e:
        return False, str(e)
    try:
        ok = backend.connect()
        line = backend.get_status().one_line() if ok else ""
    except PrinterDependencyError as e:
        return False, f"Missing dependency: {e}"
    except PrinterError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error: {e}"
    finally:
        try:
            backend.disconnect()
        except Exception:
            pass
    if ok:
        return True, f"Connected ✓  —  {line}"
    return False, ("Reached the printer but no status arrived. "
                   "Double-check the access code and that the printer is on.")


PLUGIN_SETTINGS = {
    "namespace": "printer",
    "title": "🖨  3D PRINTER",
    "fields": [
        {"key": "brand", "label": "Brand", "type": "choice",
         "options": ["bambu", "creality"], "default": "bambu"},
        {"key": "model", "label": "Model", "type": "text",
         "placeholder": "e.g. P1S / X1C / K1  (optional)"},
        {"key": "ip", "label": "IP Address", "type": "text",
         "placeholder": "e.g. 192.168.1.50  (printer screen → network)"},
        {"key": "access_code", "label": "Access Code  (Bambu)", "type": "password",
         "placeholder": "8-digit code from the printer's LAN screen"},
        {"key": "serial", "label": "Serial Number  (Bambu)", "type": "text",
         "placeholder": "printer → Settings → Device, or the sticker"},
    ],
    "action": {"label": "CONNECT & TEST", "run": _test_connection},
}


# ─────────────────────────────────────────────────────────────────────────────
# Proactive monitor — a background thread that watches the print and speaks up
# on the events that matter (finished / failed). Opt-in via 'monitor_on'.
# ─────────────────────────────────────────────────────────────────────────────
_monitor_thread: threading.Thread | None = None
_monitor_stop = threading.Event()
_announced: set = set()          # milestone keys already spoken this print
_POLL_SECONDS = 30


def _eta_clock(remaining_min) -> str | None:
    """Turn 'minutes left' into a wall-clock finish time like '15:40'."""
    try:
        m = int(remaining_min)
    except (TypeError, ValueError):
        return None
    if m <= 0:
        return None
    return (_dt.datetime.now() + _dt.timedelta(minutes=m)).strftime("%H:%M")


def _say(player, directive: str) -> None:
    """Ask JARVIS to speak (it phrases the English directive in the user's
    language). Safe no-op if the host doesn't expose request_say."""
    if player is None:
        return
    fn = getattr(player, "request_say", None)
    if callable(fn):
        try:
            fn(directive)
        except Exception:
            pass


def _log(player, msg: str) -> None:
    print(f"[Printer] {msg}")
    if player is not None:
        try:
            player.write_log(f"JARVIS: {msg}")
        except Exception:
            pass


def _monitor_loop(player):
    """Watch the print and speak up at the moments that matter — halfway, almost
    done (with time left), finished, failed. Each milestone is announced once;
    terminal states stop the loop; connection hiccups are tolerated silently."""
    while not _monitor_stop.is_set():
        try:
            st = get_active_backend().get_status()
            state = st.state

            if state == "finished":
                _say(player, "Tell the user their 3D print has finished successfully.")
                break
            if state == "failed":
                _say(player, "Warn the user that their 3D print has failed or was stopped.")
                break

            if state == "printing":
                prog = st.progress or 0
                rem  = st.remaining_min
                if prog >= 50 and "half" not in _announced:
                    _announced.add("half")
                    eta = _eta_clock(rem)
                    tail = f" It should be done around {eta}." if eta else ""
                    _say(player, "Tell the user their 3D print is halfway done, at about "
                                 f"{int(prog)} percent.{tail}")
                if ((rem is not None and rem <= 10) or prog >= 90) and "almost" not in _announced:
                    _announced.add("almost")
                    if rem is not None and rem > 0:
                        _say(player, "Tell the user their 3D print is almost finished — "
                                     f"about {int(rem)} minutes left.")
                    else:
                        _say(player, "Tell the user their 3D print is almost finished.")
        except PrinterError:
            # Not set up / unreachable — keep quiet and retry; the user may just
            # be powering the printer on.
            pass
        except Exception:
            pass
        _monitor_stop.wait(_POLL_SECONDS)


def _autostart_monitor(player) -> None:
    """Start the proactive monitor silently (no spoken confirmation). Used when
    the user checks status during an active print, so alerts flow without them
    having to ask for monitoring explicitly."""
    global _monitor_thread
    if _monitor_thread is not None and _monitor_thread.is_alive():
        return
    _monitor_stop.clear()
    _announced.clear()
    _monitor_thread = threading.Thread(target=_monitor_loop, args=(player,), daemon=True)
    _monitor_thread.start()


def _start_monitor(player) -> str:
    if _monitor_thread is not None and _monitor_thread.is_alive():
        return "I'm already keeping an eye on the print and will tell you how it's going."
    _autostart_monitor(player)
    return ("Alright — I'll keep you posted: I'll tell you when it's halfway, "
            "when it's nearly done, and the moment it finishes or if anything goes wrong.")


def _stop_monitor() -> str:
    global _monitor_thread
    _monitor_stop.set()
    _monitor_thread = None
    return "Stopped watching the print."


# ─────────────────────────────────────────────────────────────────────────────
# Live camera — the printer's own camera where the avatar normally is, so the
# user never has to open the maker's app to look inside. It feeds the HUD's
# live-camera page (the same one pushup_counter uses), which means the page's
# ✕ CLOSE button, a video taking the centre, or 'camera_off' all end it.
# ─────────────────────────────────────────────────────────────────────────────
_cam_thread: threading.Thread | None = None
_cam_stop = threading.Event()
_CAM_FPS = 20
_CAM_PAGE = 1              # the live-camera page in the HUD's centre stack
_STATUS_EVERY = 2.0        # seconds between readout refreshes on the picture


def _hud(player):
    """The main window, if this player drives one that has the camera page.
    None when running headless or answering from the phone."""
    win = getattr(player, "_win", None) if player is not None else None
    needed = ("_cam_stream_sig", "_cam_frame_sig", "_cam_stop", "_hud_cam_stack")
    return win if win is not None and all(hasattr(win, a) for a in needed) else None


def _readout(jpeg: bytes, st) -> bytes:
    """Lay a thin strip along the bottom of the frame: progress bar while it
    prints, then numbers only — %, layers, minutes left, nozzle and bed °C —
    so nothing on the picture needs translating."""
    if st is None or st.state == "offline":
        return jpeg
    try:
        import io
        from PIL import Image, ImageDraw, ImageFont
        img = Image.open(io.BytesIO(jpeg)).convert("RGB")
        w, h = img.size
        size = max(14, h // 30)
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:                       # Pillow < 10.1: fixed bitmap font
            font = ImageFont.load_default()
        bits = []
        if st.state in ("printing", "paused") and st.progress is not None:
            bits.append(f"{st.progress:.0f}%")
            if st.layer is not None and st.total_layers:
                bits.append(f"{st.layer}/{st.total_layers}")
            if st.remaining_min:
                bits.append(f"~{st.remaining_min} min")
        if st.nozzle_temp is not None:
            bits.append(f"{st.nozzle_temp:.0f}°C")
        if st.bed_temp is not None:
            bits.append(f"{st.bed_temp:.0f}°C")
        strip = int(size * 2.2)
        shade = Image.new("RGBA", (w, strip), (0, 0, 0, 140))
        img.paste(shade, (0, h - strip), shade)
        d = ImageDraw.Draw(img)
        if st.state in ("printing", "paused") and st.progress is not None:
            d.rectangle((0, h - strip, int(w * st.progress / 100), h - strip + 3),
                        fill=(0, 200, 255) if st.state == "printing" else (255, 170, 0))
        d.text((size, h - strip + (strip - size) // 2), "   ·   ".join(bits),
               font=font, fill=(235, 245, 255))
        if st.error_code:
            d.ellipse((w - size * 2, h - strip + size // 2,
                       w - size, h - strip + size * 3 // 2), fill=(255, 60, 60))
        out = io.BytesIO()
        img.save(out, "JPEG", quality=82)
        return out.getvalue()
    except Exception:
        return jpeg


def _camera_loop(player, win, feed, backend, lit_by_us: bool) -> None:
    shown = False          # has our page actually reached the screen yet?
    status, status_at = None, 0.0
    try:
        for n, jpeg in enumerate(feed.frames(_CAM_FPS)):
            if _cam_stop.is_set() or win._cam_stop.is_set():
                break
            if n == 0:
                win._cam_stream_sig.emit(True)
            try:
                page = win._hud_cam_stack.currentIndex()
            except Exception:
                page = _CAM_PAGE
            if page == _CAM_PAGE:
                shown = True
            elif shown:
                break      # a video or the webcam took the centre over
            if backend is not None and time.time() - status_at > _STATUS_EVERY:
                try:
                    status = backend.get_status()
                except Exception:
                    status = None
                status_at = time.time()
            win._cam_frame_sig.emit(_readout(jpeg, status))
        else:
            if not _cam_stop.is_set():
                _log(player, "The printer camera stream ended.")
    except Exception as e:
        _log(player, f"Camera stream error: {e}")
    finally:
        feed.close()
        try:
            still_ours = win._hud_cam_stack.currentIndex() == _CAM_PAGE
        except Exception:
            still_ours = True
        if still_ours or not shown:
            win._cam_stream_sig.emit(False)
        if lit_by_us and backend is not None:
            try:
                backend.set_light(False)   # put it back the way we found it
            except Exception:
                pass


def _stop_camera(wait: float = 3.0) -> bool:
    global _cam_thread
    running = _cam_thread is not None and _cam_thread.is_alive()
    _cam_stop.set()
    if running:
        _cam_thread.join(wait)
    _cam_thread = None
    return running


def _start_camera(player) -> str:
    global _cam_thread
    win = _hud(player)
    if win is None:
        return ("The live printer camera can only be shown on the desktop "
                "display, and there isn't one here.")
    _stop_camera()
    try:
        feed, backend = open_camera(player=player)
    except PrinterConfigError:
        return ("No printer is set up yet. Open the plugin settings and add your "
                "printer's brand, IP address and access code first.")
    except PrinterDependencyError as e:
        return f"I can't open the printer camera until a component is installed: {e}."
    except PrinterError as e:
        return f"I couldn't open the printer camera: {e}"

    # Something else on the live page (the webcam) is asked to let go first,
    # and the page's own stop flag is reset so its ✕ button can stop us.
    try:
        if win._hud_cam_stack.currentIndex() == _CAM_PAGE:
            win._cam_stop.set()
            time.sleep(0.5)
    except Exception:
        pass
    win._cam_stop.clear()

    # A dark chamber films as black. Light it for the viewing, and switch it
    # back off afterwards only if it was off to begin with.
    lit_by_us = False
    light = getattr(backend, "light_is_on", None)
    if callable(light) and light() is False:
        try:
            lit_by_us = bool(backend.set_light(True))
        except Exception:
            pass

    _cam_stop.clear()
    _cam_thread = threading.Thread(target=_camera_loop, name="printer-camera",
                                   args=(player, win, feed, backend, lit_by_us),
                                   daemon=True)
    _cam_thread.start()
    msg = "The printer camera is live on the display."
    if lit_by_us:
        msg += " I switched the chamber light on so you can see inside; it goes off again when you close the camera."
    _log(player, msg)
    return msg


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────
_CRITICAL_PROMPTS = {
    "stop": ("Stopping will cancel the current print and it can't be resumed. "
             "Are you sure you want to stop it?"),
    "home": ("This moves the print head back to its home position — best done "
             "when nothing is printing. Do you want me to home it?"),
}
_SPEED_NAMES = {1: "silent", 2: "standard", 3: "sport", 4: "ludicrous"}


def _num(value, default=None):
    """Coerce Gemini's numeric argument to an int, or return `default`."""
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return default


def run(parameters: dict, player=None, session_memory=None) -> str:
    action  = (parameters.get("action") or "").strip().lower()
    value   = parameters.get("value")
    confirm = bool(parameters.get("confirm"))

    if not action:
        return ("What would you like me to do with the printer — status, pause, "
                "resume, stop, temperature, speed, fan, or the light?")

    # Monitoring toggles don't need a live connection up front.
    if action == "monitor_on":
        msg = _start_monitor(player); _log(player, msg); return msg
    if action == "monitor_off":
        msg = _stop_monitor(); _log(player, msg); return msg

    # The camera opens its own connection (Klipper cameras need no control
    # link at all), so it is handled before the backend below.
    if action == "camera_on":
        return _start_camera(player)
    if action == "camera_off":
        return ("Closed the printer camera." if _stop_camera()
                else "The printer camera isn't open.")

    # Two-stage confirmation for destructive actions — ask first, act only once
    # the model re-calls with confirm=true after the user agrees.
    if action in _CRITICAL_PROMPTS and not confirm:
        return _CRITICAL_PROMPTS[action]

    # Everything else needs the printer. Turn connection problems into calm,
    # spoken guidance instead of raising. Passing `player` lets the connection
    # layer announce "trying again…" if it has to scan for a moved IP.
    try:
        backend = get_active_backend(player=player)
    except PrinterConfigError:
        return ("No printer is set up yet. Open the plugin settings and add your "
                "printer's brand, IP address and access code first.")
    except PrinterDependencyError as e:
        return f"I can't reach the printer until a component is installed: {e}."
    except PrinterConnectionError as e:
        return (f"I couldn't connect to the printer: {e}. "
                "Check that it's powered on and on the same network.")
    except PrinterError as e:
        return f"Printer error: {e}."

    try:
        if action == "status":
            st = backend.get_status()
            if st.state == "offline":
                return "The printer is online but hasn't reported its status yet — give it a moment."
            # While a print is running, quietly start proactive monitoring so the
            # user gets halfway / almost-done / finished alerts without asking.
            if st.state == "printing":
                _autostart_monitor(player)
            line = st.one_line()
            eta = _eta_clock(st.remaining_min)
            extra = f" Estimated finish around {eta}." if eta else ""
            _log(player, f"Status — {line}")
            return f"Here's the printer status: {line}.{extra}"

        if action == "pause":
            return ("Print paused." if backend.pause()
                    else "I couldn't send the pause command — please try again.")

        if action == "resume":
            return ("Print resumed." if backend.resume()
                    else "I couldn't send the resume command — please try again.")

        if action == "stop":
            return ("Print stopped." if backend.stop()
                    else "I couldn't send the stop command — please try again.")

        if action == "set_nozzle_temp":
            t = _num(value)
            if t is None or not (0 <= t <= 320):
                return "Tell me a nozzle temperature between 0 and 320 degrees."
            return (f"Setting the nozzle to {t}°C." if backend.set_temperature("nozzle", t)
                    else "I couldn't set the nozzle temperature — please try again.")

        if action == "set_bed_temp":
            t = _num(value)
            if t is None or not (0 <= t <= 120):
                return "Tell me a bed temperature between 0 and 120 degrees."
            return (f"Setting the bed to {t}°C." if backend.set_temperature("bed", t)
                    else "I couldn't set the bed temperature — please try again.")

        if action == "cooldown":
            ok = backend.set_temperature("nozzle", 0) and backend.set_temperature("bed", 0)
            return ("Cooling down — nozzle and bed heaters are off." if ok
                    else "I couldn't turn the heaters off — please try again.")

        if action == "set_speed":
            lvl = _num(value)
            if lvl not in (1, 2, 3, 4):
                return "Which speed profile — silent, standard, sport, or ludicrous?"
            return (f"Print speed set to {_SPEED_NAMES[lvl]}." if backend.set_speed(lvl)
                    else "I couldn't change the print speed — please try again.")

        if action == "fan_on":
            pct = max(0, min(100, _num(value, 100)))
            return (f"Part-cooling fan set to {pct}%." if backend.set_fan(True, pct)
                    else "I couldn't change the fan — this model may not support it.")

        if action == "fan_off":
            return ("Part-cooling fan turned off." if backend.set_fan(False)
                    else "I couldn't change the fan — this model may not support it.")

        if action in ("light_on", "light_off"):
            on = action == "light_on"
            return (f"Chamber light turned {'on' if on else 'off'}." if backend.set_light(on)
                    else "I couldn't change the light — this model may not support it.")

        if action == "home":
            st = backend.get_status()
            if st.state == "printing":
                return "I won't home the head while a print is running — that would ruin it."
            return ("Homing the print head." if backend.home()
                    else "I couldn't send the home command — please try again.")

        return f"I don't know the printer action '{action}'."
    except Exception as e:
        _log(player, f"Action '{action}' failed: {e}")
        return f"Sorry, the printer '{action}' command failed: {e}"
