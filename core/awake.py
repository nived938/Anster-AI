"""core/awake.py — prevents OS idle sleep while Remote Mode is set to 'ready'."""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import threading

_OS = platform.system()
_ES_CONTINUOUS = 0x80000000
_ES_SYSTEM_REQUIRED = 0x00000001

_lock = threading.Lock()
_state: dict = {"thread": None, "stop": None, "proc": None}


def supported() -> bool:
    if _OS == "Windows":
        return True
    if _OS == "Darwin":
        return shutil.which("caffeinate") is not None
    if _OS == "Linux":
        return shutil.which("systemd-inhibit") is not None and os.path.isdir("/run/systemd/system")
    return False


def held() -> bool:
    with _lock:
        th = _state.get("thread")
        proc = _state.get("proc")
        return bool((th and th.is_alive()) or (proc and proc.poll() is None))


def _windows_hold(stop: threading.Event) -> None:
    import ctypes
    k32 = ctypes.windll.kernel32
    k32.SetThreadExecutionState.argtypes = [ctypes.c_uint32]
    k32.SetThreadExecutionState.restype = ctypes.c_uint32
    try:
        k32.SetThreadExecutionState(_ES_CONTINUOUS | _ES_SYSTEM_REQUIRED)
        stop.wait()
    finally:
        try:
            k32.SetThreadExecutionState(_ES_CONTINUOUS)
        except Exception:
            pass


def hold() -> bool:
    if held():
        return True
    if not supported():
        return False
    with _lock:
        if _OS == "Windows":
            stop = threading.Event()
            th = threading.Thread(target=_windows_hold, args=(stop,), name="remote-mode-awake", daemon=True)
            th.start()
            _state["stop"] = stop
            _state["thread"] = th
            return True
        pid = os.getpid()
        if _OS == "Darwin":
            cmd = ["caffeinate", "-i", "-w", str(pid)]
        else:
            cmd = [
                "systemd-inhibit", "--what=sleep", "--mode=block",
                "--who=JARVIS", "--why=Remote Mode: reachable from phone",
                "sh", "-c", f"while kill -0 {pid} 2>/dev/null; do sleep 30; done",
            ]
        try:
            _state["proc"] = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError:
            return False


def release() -> None:
    with _lock:
        stop = _state.get("stop")
        proc = _state.get("proc")
        _state["stop"] = None
        _state["thread"] = None
        _state["proc"] = None
    if stop is not None:
        stop.set()
    if proc is not None:
        try:
            proc.terminate()
        except OSError:
            pass
