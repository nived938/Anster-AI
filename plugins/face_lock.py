"""
Plugin — Face Lock: the assistant works only for its owner's face.

    "Look at my camera and activate face recognition"
        → the window turns into a face scan: straight on, a little left, a
          little right. The face is kept as numbers, on this computer only.
    The next start
        → "FACE ACTIVATION REQUIRED". The owner looks at the camera, turns
          their head the way the arrows ask, and is greeted by the nickname
          they chose ("Welcome, Strongest Avenger"). Anyone else: "Access
          denied" - and the assistant does not listen to them.
    "Lock yourself" → the same lock, now.
    "Forget my face" → the face is deleted and nothing locks any more.

Switching the plugin on starts the face scan by itself.

HOW IT LOCKS
    Through core/inputlock, the lock any plugin can hold: while it is held this
    computer's microphone is not listened to and the window is covered (no
    typing, no settings). Requests from the phone still work - they come through
    the owner's own linked account. If the camera breaks or the face is not
    recognised, "Unlock another way" on the lock screen takes the licence key.
    Without a licence key (the open-source edition) it never locks at start.

WHAT IT IS NOT
    A lock against people at the keyboard - family, coworkers - not against a
    prepared attack: the head-turn check stops a photo, not a video made for it
    or a skilled mask, and a webcam is not an infrared face sensor. The
    computer's own sign-in stays the real lock.

THE CAMERA
    The one chosen in AUDIO & CAMERA (core/cameras, by name), watched while it
    is used: a camera that stops filming is replaced, and when another program
    holds it the lock screen names that program.

The seeing and drawing: _face_lock_core.py. The models: models/face (NOTICE).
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
    'plugins._face_lock_core': (
        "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"
        "St9+mdIX4q9K7PW/VZvQOw=="
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import threading
import time

from core.lazyimport import installed

if not installed("cv2"):        # pragma: no cover
    raise ImportError("face_lock needs OpenCV, which is not installed. "
                      "Run: pip install opencv-python")

try:
    from plugins import _face_lock_core as fc
except ImportError:             # loaded outside the package
    import _face_lock_core as fc  # type: ignore

from core import inputlock

_NS = "face_lock"
_OWNER = "face_lock"
_FPS = 15
_MATCH_FRAMES = 3            # frames in a row that must match
_STRANGER_FRAMES = 10        # frames in a row of somebody else before "Access denied"
_TURN_SECONDS = 7.0
_DENIED_SHOWN = 2.5
_DENIED_SAID_EVERY = 3.0     # each denial said, never two at once
_ENROL_SECONDS = 45.0
_ENROL_PLAN = (("front", 4), ("left", 2), ("right", 2))

# Everything the lock screen says. English; shown in the interface language
# (tools/i18n/translate.py --phrases ships these, core/i18n.phrase finds them).
_T_REQUIRED = "Face activation required"
_T_ENROL = "Face enrollment"
_T_CONFIRMED = "Identity confirmed"
_T_SAVED = "Face saved"
_L_LOOK = "Look at the camera"
_L_CLOSER = "Come a little closer to the camera"
_L_ONE = "Only one face, please"
_L_STRAIGHT = "Look straight at the camera"
_L_LEFT = "Turn your head to the left"
_L_RIGHT = "Turn your head to the right"
_L_ENROL_LEFT = "Now turn your head a little to the left"
_L_ENROL_RIGHT = "Now turn your head a little to the right"
_L_AGAIN = "Let's try that again"
_L_DENIED = "Access denied"
_L_NO_CAMERA = "The camera is not available"
_L_IN_USE = "{app} is using the camera - close it"
_L_WELCOME = "Welcome, {name}"
_L_WELCOME_BACK = "Welcome back"
_L_DONE = "Your face is kept only on this computer"

PLUGIN = {
    # For the plugin manager (core/plugin_loader): never sent to a model.
    "level": "basic",
    "label": "Face Lock",
    "summary": ("JARVIS works only for your face: it scans you at start and greets you by "
                "the name you choose; anyone else gets \"Access denied\"."),
    "setup": [
        "Needs a webcam - choose it in AUDIO & CAMERA.",
        "Switch it on and look at the camera - JARVIS learns your face (straight, left, right).",
        "Write the name it should greet you with in its settings.",
        "From then on JARVIS does not listen to this computer until it sees you. "
        "The phone still works.",
        "Camera broken or not recognised? \"Unlock another way\" on the lock screen takes "
        "your licence key.",
        "Say: \"Lock yourself\" to lock it now, \"Forget my face\" to delete your face.",
    ],
    # Literal: read without importing (core/plugin_loader.peek). Every line
    # below appears here - tools/test_face_lock.py checks it.
    "phrases": [
        "Face activation required",
        "Face enrollment",
        "Identity confirmed",
        "Face saved",
        "Look at the camera",
        "Come a little closer to the camera",
        "Only one face, please",
        "Look straight at the camera",
        "Turn your head to the left",
        "Turn your head to the right",
        "Now turn your head a little to the left",
        "Now turn your head a little to the right",
        "Let's try that again",
        "Access denied",
        "The camera is not available",
        "{app} is using the camera - close it",
        "Welcome, {name}",
        "Welcome back",
        "Your face is kept only on this computer",
    ],
    "name": "face_lock",
    "brief": "Face Lock: learn the owner's face, lock the assistant until it sees them, forget the face.",
    "description": (
        "Face Lock - the assistant works only for its owner's face, seen through the WEBCAM. "
        "action='enroll': learn (or learn again) the user's face - 'activate face recognition', "
        "'look at my camera and remember my face', 'set up face lock'. It runs a short scan "
        "and returns when it is done. "
        "action='lock': lock the assistant now until the owner's face is seen - 'lock "
        "yourself', 'lock JARVIS'. "
        "action='forget': delete the saved face - 'forget my face', 'turn face recognition off'. "
        "action='status': whether a face is saved and the lock is on. "
        "Never use screen_process or the camera tools for these."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "'enroll', 'lock', 'forget' or 'status'"},
        },
        "required": ["action"],
    },
}

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "🔒  FACE LOCK",
    "fields": [
        {"key": "nickname", "label": "The name it greets you with", "type": "text",
         "placeholder": "e.g. Strongest Avenger - empty: your name"},
        {"key": "lock_on_start", "label": "Lock until it sees my face, every start",
         "type": "toggle", "default": True},
        {"key": "liveness", "label": "Ask me to turn my head (a photo cannot)",
         "type": "toggle", "default": True},
        {"key": "strictness", "label": "How close the match must be", "type": "choice",
         "options": ["Normal", "Strict", "Relaxed"], "default": "Normal"},
    ],
    "action": {"label": "SCAN MY FACE", "run": lambda values: _enrol_from_settings()},
}

_busy = threading.Lock()


# ── settings ─────────────────────────────────────────────────────────────────

def _setting(key: str, default=None):
    try:
        from memory.config_manager import get_plugin_setting
        val = get_plugin_setting(_NS, key, default)
    except Exception:
        return default
    return default if val in (None, "") else val


def _toggle(key: str, default: bool) -> bool:
    val = _setting(key, default)
    return val if isinstance(val, bool) else default


def _threshold() -> float:
    return fc.STRICTNESS.get(str(_setting("strictness", "Normal")), fc.STRICTNESS["Normal"])


def _nickname() -> str:
    nick = " ".join(str(_setting("nickname", "") or "").split())[:60]
    if nick:
        return nick
    try:
        from memory.config_manager import get_user_name
        return " ".join(str(get_user_name() or "").split())[:60]
    except Exception:
        return ""


def _camera_index() -> int | None:
    """The camera chosen in the devices panel (by name, core/cameras), or None:
    the first camera that films."""
    try:
        from core import cameras
        return cameras.chosen()
    except Exception:
        return None


def _enabled() -> bool:
    try:
        from memory.config_manager import get_plugin_enabled
        return get_plugin_enabled(PLUGIN["name"], False)
    except Exception:
        return False


# ── speaking ─────────────────────────────────────────────────────────────────

def _say(text: str, wait: float = 30.0) -> None:
    """Said as it is (in the user's language), once the assistant can speak."""
    def go():
        ui = inputlock.interface(wait)
        if ui is None:
            return
        deadline = time.monotonic() + wait
        while not inputlock.can_speak() and time.monotonic() < deadline:
            time.sleep(0.3)
        say = getattr(ui, "request_announce", None)
        if inputlock.can_speak() and callable(say):
            try:
                say(text)
            except Exception as e:
                print(f"[FaceLock] could not speak: {e}")
    threading.Thread(target=go, daemon=True, name="face-lock-say").start()


def _no_camera(tone: str = "bad") -> None:
    """Why there is no picture - by name when another program holds the camera
    (closing it brings the picture back by itself)."""
    from core import cameras
    app = cameras.in_use_by()
    if app:
        inputlock.show(_OWNER, line=_L_IN_USE, tone=tone, values={"app": app})
    else:
        inputlock.show(_OWNER, line=_L_NO_CAMERA, tone=tone)


def _hold_frames(cam, eyes, tone: str, seconds: float, **draw) -> None:
    """Keep the camera view moving in one colour for a moment (a result)."""
    end = time.monotonic() + seconds
    t0 = time.monotonic()
    while time.monotonic() < end:
        frame = cam.read()
        if frame is None:
            break
        faces = eyes.faces(frame)
        fc.draw(frame, faces[0] if faces else None, tone, time.monotonic() - t0, **draw)
        inputlock.frame(_OWNER, fc.jpeg(frame))
        time.sleep(1.0 / _FPS)


# ── learning the face ────────────────────────────────────────────────────────

def enrol() -> tuple[bool, str]:
    """Scan the face (straight, left, right) and keep it. (ok, what happened)."""
    if not fc.models_present():
        return False, "The face models are missing from this installation; reinstalling fixes it."
    if not _busy.acquire(blocking=False):
        return False, "A face scan is already running."
    cam = fc.Camera(_camera_index())
    try:
        if not cam.open():
            from core import cameras
            app = cameras.in_use_by()
            return False, (f"{app} is using the camera; closing it frees the camera." if app else
                           "No camera shows a live picture - it may be in use by another "
                           "program, or there is none.")
        eyes = fc.Eyes()
        inputlock.hold(_OWNER, _T_ENROL, _L_STRAIGHT, fallback=False)
        total = sum(n for _p, n in _ENROL_PLAN)
        feats = []
        t0 = time.monotonic()
        deadline = t0 + _ENROL_SECONDS
        for phase, count in _ENROL_PLAN:
            line = {"front": _L_STRAIGHT, "left": _L_ENROL_LEFT, "right": _L_ENROL_RIGHT}[phase]
            inputlock.show(_OWNER, line=line, tone="idle" if phase == "front" else "busy")
            got, last = 0, 0.0
            while got < count:
                now = time.monotonic()
                if now > deadline:
                    return False, ("The face scan ran out of time - the face was not seen clearly "
                                   "enough. Good light and looking at the camera help.")
                frame = cam.read()
                if frame is None:                  # a frozen camera is being replaced
                    _no_camera("idle")
                    time.sleep(0.3)
                    continue
                faces = eyes.faces(frame)
                face = faces[0] if faces else None
                shown = line
                if len(faces) > 1 and faces[1].w > faces[0].w * 0.6:
                    shown = _L_ONE
                elif face is not None and not fc.big_enough(face, frame):
                    shown = _L_CLOSER
                elif face is not None and face.score >= 0.9 and now - last > 0.25:
                    yaw = face.yaw()
                    pose = (abs(yaw) < fc.FRONTAL if phase == "front"
                            else yaw <= -0.10 if phase == "left" else yaw >= 0.10)
                    if pose:
                        feats.append(eyes.feature(frame, face))
                        got += 1
                        last = now
                inputlock.show(_OWNER, line=shown)
                fc.draw(frame, face, "idle" if phase == "front" else "busy", now - t0,
                        side=None if phase == "front" else phase, ticks=(len(feats), total))
                inputlock.frame(_OWNER, fc.jpeg(frame))
                time.sleep(1.0 / _FPS)
        if not fc.same_person(feats):
            return False, ("Different faces were seen during the scan. It needs only the owner "
                           "in view - try again.")
        import numpy as np
        fc.save_profile(np.stack(feats))
        inputlock.show(_OWNER, title=_T_SAVED, line=_L_DONE, tone="ok")
        _hold_frames(cam, eyes, "ok", 1.4, ticks=(total, total))
        print(f"[FaceLock] face saved ({len(feats)} views)", flush=True)
        return True, _after_enrol_note(len(feats))
    except Exception as e:
        print(f"[FaceLock] face scan failed: {type(e).__name__}: {e}")
        return False, f"The face scan failed ({type(e).__name__})."
    finally:
        cam.release()
        inputlock.release(_OWNER)
        _busy.release()


def _after_enrol_note(views: int) -> str:
    if not _toggle("lock_on_start", True):
        return (f"The user's face is saved ({views} views, only on this computer). Locking at "
                "start is switched off in Face Lock's settings, so it locks only when asked "
                "('lock yourself').")
    if not inputlock.fallback_available():
        return (f"The user's face is saved ({views} views, only on this computer), but this "
                "edition has no licence key to unlock it another way, so it never locks at start "
                "- only when asked ('lock yourself').")
    return (f"The user's face is saved ({views} views, only on this computer). Face Lock is on: "
            "from the next start the assistant will not listen to this computer until it sees "
            "the user's face. The phone keeps working, and 'Unlock another way' on the lock "
            "screen takes the licence key. Tell the user this briefly in their language.")


def _enrol_from_settings() -> tuple[bool, str]:
    ok, note = enrol()
    return ok, ("Face saved. From the next start JARVIS needs to see you." if ok else note)


# ── the lock ─────────────────────────────────────────────────────────────────

def lock(reason: str = "") -> bool:
    """Lock now and watch the camera until the owner is seen. False when it
    cannot (no face saved, a scan already running)."""
    profile = fc.load_profile()
    if profile is None or not fc.models_present():
        return False
    if not _busy.acquire(blocking=False):
        return False
    inputlock.hold(_OWNER, _T_REQUIRED, _L_LOOK, fallback=True)
    print(f"[FaceLock] locked{' (' + reason + ')' if reason else ''}", flush=True)
    threading.Thread(target=_guard, args=(profile,), daemon=True, name="face-lock").start()
    return True


def _guard(profile) -> None:
    cam = fc.Camera(_camera_index())
    said = 0.0
    try:
        _say(_T_REQUIRED + ".")
        eyes = fc.Eyes()
        threshold = _threshold()
        liveness = _toggle("liveness", True)
        state, side, side_until = "scan", None, 0.0
        streak = strangers = 0
        denied_until = 0.0
        t0 = time.monotonic()
        while inputlock.holds(_OWNER):
            now = time.monotonic()
            frame = cam.read()
            if frame is None:
                _no_camera()
                inputlock.frame(_OWNER, fc.jpeg(fc.draw(fc.blank(), None, "bad", now - t0)))
                time.sleep(1.0)
                continue
            faces = eyes.faces(frame)
            face = faces[0] if faces else None
            line, tone, progress = _L_LOOK, "idle", None

            if face is None or not fc.big_enough(face, frame):
                streak = strangers = 0
                if state == "turn":
                    state, line = "scan", _L_AGAIN
                elif face is not None:
                    line = _L_CLOSER
            else:
                sim = fc.similarity(eyes.feature(frame, face), profile)
                if state == "scan":
                    if sim >= threshold:
                        streak, strangers = streak + 1, 0
                    elif sim < fc.STRANGER_BELOW:
                        # counted again once the last "Access denied" has been shown
                        streak, strangers = 0, strangers + (now >= denied_until)
                    else:
                        streak = max(0, streak - 1)
                    progress = streak / _MATCH_FRAMES
                    if streak >= _MATCH_FRAMES:
                        if liveness:
                            state, side, side_until = "turn", fc.pick_side(), now + _TURN_SECONDS
                        else:
                            state = "ok"
                    elif strangers >= _STRANGER_FRAMES:
                        strangers = 0
                        denied_until = now + _DENIED_SHOWN
                        print("[FaceLock] a face that is not the owner's", flush=True)
                        if now - said > _DENIED_SAID_EVERY:
                            said = now
                            _say(_L_DENIED + ".", wait=5.0)
                elif state == "turn":
                    if sim < fc.TURN_KEEP:
                        state, streak, line = "scan", 0, _L_AGAIN
                    elif fc.turned(face, side):
                        print(f"[FaceLock] head turned {side} (yaw {face.yaw():+.2f})", flush=True)
                        state = "ok"
                    elif now > side_until:
                        state, streak, line = "scan", 0, _L_AGAIN

            if state == "turn":
                line, tone = (_L_LEFT if side == "left" else _L_RIGHT), "busy"
            if now < denied_until and state == "scan":
                line, tone = _L_DENIED, "bad"
            if state == "ok":
                break
            inputlock.show(_OWNER, line=line, tone=tone)
            fc.draw(frame, face, tone, now - t0, progress=progress,
                    side=side if state == "turn" else None)
            inputlock.frame(_OWNER, fc.jpeg(frame))
            time.sleep(1.0 / _FPS)

        if state == "ok" and inputlock.holds(_OWNER):
            name = _nickname()
            if name:
                inputlock.show(_OWNER, title=_T_CONFIRMED, line=_L_WELCOME, tone="ok",
                               values={"name": name})
            else:
                inputlock.show(_OWNER, title=_T_CONFIRMED, line=_L_WELCOME_BACK, tone="ok")
            print("[FaceLock] owner recognised", flush=True)
            _say(f"Welcome, {name}." if name else "Welcome back.")
            _hold_frames(cam, eyes, "ok", 1.6, progress=1.0)
    except Exception as e:
        # A broken scan must not leave a lock nobody can lift by face: the
        # licence key still works, and the screen says what happened.
        print(f"[FaceLock] the lock's scan failed: {type(e).__name__}: {e}")
        inputlock.show(_OWNER, line=_L_NO_CAMERA, tone="bad")
        while inputlock.holds(_OWNER):
            time.sleep(1.0)
    finally:
        cam.release()
        inputlock.release(_OWNER)
        _busy.release()


# ── the tool ─────────────────────────────────────────────────────────────────

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = str((parameters or {}).get("action") or "").strip().lower()
    if action in ("enroll", "enrol", "activate", "setup", "scan"):
        ok, note = enrol()
        return note if ok else f"status=failed reason={note} Say so briefly in the user's language."
    if action == "lock":
        if not fc.has_profile():
            return ("status=failed reason=no face is saved yet. Offer to learn the user's face "
                    "first (Face Lock, action='enroll').")
        if not inputlock.fallback_available():
            return ("status=failed reason=this edition has no licence key to unlock with if the "
                    "face is not recognised, so it does not lock.")
        if not lock("asked"):
            return "status=failed reason=a face scan is already running."
        return "Locked: the assistant waits for the owner's face. Confirm in a few words."
    if action in ("forget", "delete", "off"):
        gone = fc.forget_profile()
        return ("The saved face is deleted; nothing locks any more." if gone
                else "No face was saved, so there was nothing to delete.")
    if action == "status":
        if not fc.has_profile():
            return "No face is saved. Face Lock locks nothing until the user's face is learnt."
        on = _toggle("lock_on_start", True) and inputlock.fallback_available()
        return ("A face is saved. " + ("It locks at every start until it sees the owner."
                                       if on else "It locks only when asked."))
    return "status=failed reason=unknown action; use enroll, lock, forget or status."


# ── at start, and when switched on ───────────────────────────────────────────

_on_at_start = _enabled()
_offered = False


def describe():
    """Asked each time a session is built while the plugin is ON. Switched on
    during this run with no face saved: the face scan starts by itself."""
    global _offered
    if not _on_at_start and not _offered and not fc.has_profile():
        _offered = True
        threading.Thread(target=_first_scan, daemon=True, name="face-lock-first").start()
    return None


def _first_scan() -> None:
    if inputlock.interface(60) is None:
        return
    deadline = time.monotonic() + 30
    while not inputlock.can_speak() and time.monotonic() < deadline:
        time.sleep(0.3)
    _say("Face Lock is on. Look at the camera - I'll learn your face.", wait=10.0)
    time.sleep(3.0)
    ok, note = enrol()
    _say("Your face is saved. While Face Lock is on, JARVIS needs to see your face each time "
         "it starts, and won't listen until it does." if ok else note)


def _lock_at_start() -> None:
    # The interface comes up right after plugin discovery and before the
    # microphone opens (main.py) - and never in a test that imports this file.
    if inputlock.interface(120) is None:
        return
    if not (_enabled() and _toggle("lock_on_start", True) and fc.has_profile()):
        return
    if not inputlock.fallback_available():
        print("[FaceLock] not locking at start: no licence key to unlock with otherwise")
        return
    lock("start")


if _on_at_start:
    threading.Thread(target=_lock_at_start, daemon=True, name="face-lock-start").start()
