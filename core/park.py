"""core/park.py — sleep, hibernate, and waitable wake-timer helpers (Windows)."""
from __future__ import annotations

import platform
import threading
import time
from typing import Callable

_OS = platform.system()
_lock = threading.Lock()
_listeners: list[Callable[[str], None]] = []
_stats = {
    "parked": False,
    "sleeps": 0,
    "checks": 0,
    "awake_seconds": 0.0,
    "longest_awake": 0.0,
    "asleep_seconds": 0.0,
}


def on_power(fn: Callable[[str], None]) -> None:
    with _lock:
        if fn not in _listeners:
            _listeners.append(fn)


def _emit(event: str) -> None:
    with _lock:
        subs = list(_listeners)
    for fn in subs:
        try:
            fn(event)
        except Exception as e:
            print(f"[park] listener {e}")


def stats() -> dict:
    with _lock:
        return dict(_stats)


def capabilities() -> dict:
    if _OS != "Windows":
        return {"supported": False, "sleep": False, "hibernate": False}
    try:
        import ctypes

        class _PowerCaps(ctypes.Structure):
            _fields_ = [
                ("PowerButtonPresent", ctypes.c_ubyte),
                ("SleepButtonPresent", ctypes.c_ubyte),
                ("LidPresent", ctypes.c_ubyte),
                ("SystemS1", ctypes.c_ubyte),
                ("SystemS2", ctypes.c_ubyte),
                ("SystemS3", ctypes.c_ubyte),
                ("SystemS4", ctypes.c_ubyte),
                ("SystemS5", ctypes.c_ubyte),
                ("HiberFilePresent", ctypes.c_ubyte),
                ("FullWake", ctypes.c_ubyte),
                ("VideoDimPresent", ctypes.c_ubyte),
                ("ApmPresent", ctypes.c_ubyte),
                ("UpsPresent", ctypes.c_ubyte),
                ("ThermalControl", ctypes.c_ubyte),
                ("ProcessorThrottle", ctypes.c_ubyte),
                ("ProcessorMinThrottle", ctypes.c_ubyte),
                ("ProcessorMaxThrottle", ctypes.c_ubyte),
                ("FastSystemS4", ctypes.c_ubyte),
                ("Hiberboot", ctypes.c_ubyte),
                ("WakeAlarmPresent", ctypes.c_ubyte),
                ("AoAc", ctypes.c_ubyte),
                ("DiskSpinDown", ctypes.c_ubyte),
                ("HiberFileType", ctypes.c_ubyte),
                ("AoAcConnectivitySupported", ctypes.c_ubyte),
                ("spare3", ctypes.c_ubyte * 6),
                ("SystemBatteriesPresent", ctypes.c_ubyte),
                ("BatteriesAreShortTerm", ctypes.c_ubyte),
                ("BatteryScale", ctypes.c_ubyte * 36),
                ("AcOnLineWake", ctypes.c_uint32),
                ("SoftLidWake", ctypes.c_uint32),
                ("RtcWake", ctypes.c_uint32),
                ("MinDeviceWakeState", ctypes.c_uint32),
                ("DefaultLowLatencyWake", ctypes.c_uint32),
            ]

        buf = _PowerCaps()
        ok = ctypes.windll.powrprof.GetPwrCapabilities(ctypes.byref(buf))
        if not ok:
            return {"supported": False, "sleep": False, "hibernate": False}
        can_sleep = bool(buf.SystemS1 or buf.SystemS2 or buf.SystemS3 or buf.AoAc)
        can_hiber = bool(buf.SystemS4 and buf.HiberFilePresent)
        return {
            "supported": can_sleep or can_hiber,
            "sleep": can_sleep,
            "hibernate": can_hiber,
            "laptop": bool(buf.SystemBatteriesPresent),
            "fast_startup": bool(buf.Hiberboot),
        }
    except Exception:
        return {"supported": False, "sleep": False, "hibernate": False}


class WinTimer:
    """CreateWaitableTimerW wrapper capable of waking Windows from sleep."""

    def __init__(self):
        if _OS != "Windows":
            raise RuntimeError("waitable wake timers require Windows")
        import ctypes
        from ctypes import wintypes

        self._ctypes = ctypes
        self._k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self._k32.CreateWaitableTimerW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        self._k32.CreateWaitableTimerW.restype = wintypes.HANDLE
        self._k32.SetWaitableTimer.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(ctypes.c_longlong), wintypes.LONG,
            wintypes.LPVOID, wintypes.LPVOID, wintypes.BOOL,
        ]
        self._k32.SetWaitableTimer.restype = wintypes.BOOL
        self._k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        self._k32.CancelWaitableTimer.argtypes = [wintypes.HANDLE]
        self._k32.CloseHandle.argtypes = [wintypes.HANDLE]
        self.handle = self._k32.CreateWaitableTimerW(None, True, None)
        if not self.handle:
            raise OSError("CreateWaitableTimerW failed")

    def arm(self, seconds: float) -> None:
        due = self._ctypes.c_longlong(-int(max(1.0, float(seconds)) * 10_000_000))
        self._ctypes.set_last_error(0)
        ok = self._k32.SetWaitableTimer(self.handle, self._ctypes.byref(due), 0, None, None, True)
        if not ok:
            err = self._ctypes.get_last_error()
            raise OSError(f"SetWaitableTimer failed ({err}) — wake timers may be disabled")

    def fired(self, timeout_ms: int = 0) -> bool:
        return self._k32.WaitForSingleObject(self.handle, timeout_ms) == 0

    def cancel(self) -> None:
        self._k32.CancelWaitableTimer(self.handle)

    def close(self) -> None:
        if self.handle:
            self._k32.CloseHandle(self.handle)
            self.handle = None


def _enable_shutdown_privilege() -> None:
    import ctypes
    from ctypes import wintypes

    class _LUID(ctypes.Structure):
        _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]

    class _TOKEN_PRIVILEGES(ctypes.Structure):
        _fields_ = [("PrivilegeCount", wintypes.DWORD), ("Luid", _LUID), ("Attributes", wintypes.DWORD)]

    advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    token = wintypes.HANDLE()
    if not advapi.OpenProcessToken(k32.GetCurrentProcess(), 0x0028, ctypes.byref(token)):
        raise OSError("could not open process token")
    try:
        luid = _LUID()
        if not advapi.LookupPrivilegeValueW(None, "SeShutdownPrivilege", ctypes.byref(luid)):
            raise OSError("no SeShutdownPrivilege")
        tp = _TOKEN_PRIVILEGES(1, luid, 0x00000002)
        if not advapi.AdjustTokenPrivileges(token, False, ctypes.byref(tp), 0, None, None):
            raise OSError("could not adjust shutdown privilege")
    finally:
        k32.CloseHandle(token)


def suspend(hibernate: bool = False) -> tuple[bool, str]:
    if _OS != "Windows":
        return False, "sleep control is only implemented on Windows"
    try:
        import ctypes
        _enable_shutdown_privilege()
        _emit("sleep")
        t0 = time.monotonic()
        ok = ctypes.windll.powrprof.SetSuspendState(bool(hibernate), False, False)
        dt = max(0.0, time.monotonic() - t0)
        with _lock:
            _stats["sleeps"] += 1
            _stats["asleep_seconds"] += dt
        _emit("wake")
        return (True, "ok") if ok else (False, "Windows refused to sleep")
    except Exception as e:
        return False, str(e)


def try_timer(seconds: float = 60.0) -> dict:
    """Test whether Windows can arm a wake timer, sleep, and wake itself."""
    if _OS != "Windows":
        return {"ok": False, "why": "unsupported"}
    timer = None
    try:
        timer = WinTimer()
        timer.arm(seconds)
        t0 = time.monotonic()
        ok, msg = suspend(hibernate=False)
        elapsed = round(time.monotonic() - t0, 1)
        if not ok:
            return {"ok": False, "why": msg, "seconds": elapsed}
        return {"ok": timer.fired(1000), "why": "fired" if timer.fired(0) else "woken-otherwise", "seconds": elapsed}
    except Exception as e:
        return {"ok": False, "why": str(e)}
    finally:
        if timer is not None:
            try:
                timer.cancel()
                timer.close()
            except Exception:
                pass
