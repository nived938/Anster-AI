"""core/remotemode.py — Remote Mode policy, power control, and smart-plug settings."""
from __future__ import annotations

import contextlib
import ipaddress
import re
import socket
import subprocess
import urllib.parse

import psutil

from core import awake, park, smartplug, upnp
from memory.config_manager import get_remote_mode, get_smart_plug, save_remote_mode, save_smart_plug

_MAC_RE = re.compile(r"^[0-9A-F]{2}(:[0-9A-F]{2}){5}$")


class Invalid(ValueError):
    pass


def mode() -> str:
    return str(settings().get("mode") or "off")


def allowed(key: str) -> bool:
    cfg = settings()
    if not cfg.get("master", False):
        return False
    return bool(cfg.get(key, False))


def check_seconds() -> int:
    return int(settings().get("check_seconds") or 300)


def settings() -> dict:
    return get_remote_mode()


def local_mac() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("192.0.2.1", 80))
            ip = s.getsockname()[0]
        finally:
            s.close()
        for addrs in psutil.net_if_addrs().values():
            has_ip = any(getattr(a, "address", "") == ip for a in addrs)
            if has_ip:
                for a in addrs:
                    mac = str(getattr(a, "address", "") or "").replace("-", ":").upper()
                    if _MAC_RE.match(mac):
                        return mac
    except Exception:
        pass
    return ""


def apply() -> None:
    cfg = settings()
    if cfg.get("mode") == "ready" or cfg.get("awake"):
        awake.hold()
    else:
        awake.release()


def set_mode(mode: str) -> dict:
    m = str(mode or "off").strip().lower()
    if m not in ("ready", "sleep", "off"):
        raise Invalid("mode must be ready, sleep, or off")
    save_remote_mode(mode=m, awake=(m == "ready"))
    apply()
    return settings()


def set_phone_control(**fields) -> dict:
    allowed = {
        "master", "accept_commands", "allow_screen", "allow_camera",
        "files_in", "files_out", "speak_phone_answers", "confirm_scope", "confirm_count",
    }
    clean = {k: v for k, v in fields.items() if k in allowed}
    save_remote_mode(**clean)
    return settings()


def stop_everything() -> dict:
    save_remote_mode(master=False, accept_commands=False, allow_screen=False,
                     allow_camera=False, files_in=False, files_out=False)
    return settings()


def speaks_phone_answers() -> bool:
    return bool(settings().get("speak_phone_answers", False))


def save_wol(host: str, port: int = 9, mac: str = "") -> dict:
    h = (host or "").strip()
    m = (mac or local_mac()).strip().replace("-", ":").upper()
    try:
        p = int(port)
    except (TypeError, ValueError) as e:
        raise Invalid("port must be 1..65535") from e
    if not (1 <= p <= 65535):
        raise Invalid("port must be 1..65535")
    if m and not _MAC_RE.match(m):
        raise Invalid("invalid MAC address")
    save_remote_mode(wake_host=h, wake_port=p, wake_mac=m)
    return settings()


def _internet_url(url: str) -> bool:
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        return False
    host = u.hostname.lower()
    if host == "localhost" or host.endswith((".local", ".lan", ".home", ".internal")):
        return False
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_global
    except ValueError:
        return True


def save_plug(cfg: dict) -> dict:
    kind = str((cfg or {}).get("kind") or "").strip().lower()
    if kind not in smartplug.KINDS:
        raise Invalid(f"unsupported smart plug kind: {kind!r}")
    if kind == "link":
        on_url = str(cfg.get("on_url") or "").strip()
        if not _internet_url(on_url):
            raise Invalid("on_url must be a public http(s) URL")
        off_url = str(cfg.get("off_url") or "").strip()
        if off_url and not _internet_url(off_url):
            raise Invalid("off_url must be a public http(s) URL")
    save_smart_plug(cfg)
    return get_smart_plug()


def screen_off_now(lock: bool | None = None) -> bool:
    if lock is None:
        lock = bool(settings().get("lock_on_off", True))
    try:
        import ctypes
        if lock:
            ctypes.windll.user32.LockWorkStation()
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
        return True
    except Exception:
        return False


def shutdown_now(delay: int = 30, hibernate: bool = False) -> bool:
    if hibernate:
        ok, _ = park.suspend(hibernate=True)
        return ok
    try:
        subprocess.Popen(["shutdown", "/s", "/t", str(max(0, int(delay)))])
        return True
    except OSError:
        return False


@contextlib.contextmanager
def hybrid_paused():
    """Temporarily pause Remote Mode awake-hold while parking/sleeping the PC."""
    was_held = awake.held()
    if was_held:
        awake.release()
    try:
        yield
    finally:
        if was_held:
            awake.hold()


def record_park(info_dict: dict | None = None) -> None:
    if isinstance(info_dict, dict):
        save_remote_mode(last_park=dict(info_dict))


def merged(cfg: dict | None = None) -> dict:
    """Merge plugin cloud_agent config with Remote Mode settings (remote wins on shared fields)."""
    out = dict(cfg or {})
    rm = settings()
    out.setdefault("accept_commands", bool(rm.get("accept_commands", False)))
    out.setdefault("allow_screen", bool(rm.get("allow_screen", False)))
    out.setdefault("files_in", bool(rm.get("files_in", False)))
    out.setdefault("files_out", bool(rm.get("files_out", False)))
    if rm.get("wake_host"):
        out["wake_host"] = rm["wake_host"]
        out["wake_port"] = rm.get("wake_port", 9)
        out["wake_mac"] = rm.get("wake_mac", "")
    plug = get_smart_plug()
    if plug.get("on_url"):
        out["plug_url"] = plug["on_url"]
    return out


def info() -> dict:
    return {
        "settings": settings(),
        "awake_supported": awake.supported(),
        "awake_held": awake.held(),
        "power": park.capabilities(),
        "sleep_stats": park.stats(),
        "mac": local_mac(),
        "plug": {k: v for k, v in get_smart_plug().items() if k not in ("access_secret", "auth_key", "secret", "token")},
        "network": upnp.probe(timeout=1.5),
    }
