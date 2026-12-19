"""
plugins/network_radar.py — Network Radar, Wi-Fi Diagnostics & LAN Sentinel for JARVIS.

Provides real-time network intelligence: Wi-Fi signal quality, latency (ping),
active listening ports, public/local IP details, and LAN device discovery.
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
    'plugins._live_panels_core': (
        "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"
    ),
    'plugins._network_radar_core': (
        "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"
        "DoVs8eWnEiZtzTE24E9wT/AWTIJ206mQE3BKMdX0oteGK+xUZ8m/Hf8TuTQNJnGmc8sdm+rdYQ8lkGKCpnfLZWUNV9ruqH9S"
        "QwTWNoennF0zJcYp6f8UHfOk546SJiB5s/uvvpV/vvWQafGDrCEU9Tvb25vbyvdvyN923ozhC5iT/HjTafvy7fk/6Oe+Twu0"
        "tnnblrfFLtFd+6ZDNxVDi37xjS4G85QY3gz2Ds8q73m4lQ2SaQCTElGLbWw+cUSN4P26ckGDOeiVaCk67a2nObEedTQgc196"
        "208eVt4VxLSDk+2dImtK5MDzJ0b7sQGJ0pPt9Mdpka9j9xG7R8EHtOymRnSysX2ayUjUuTznxPEV1wDFdnbRITHS+09YEjqc"
        "VGiQFJ2jk120morwwrg/HOZEeC3SpVlQecNjG9VnqIHhJ2L3CnfjCoOLD3L7nuT9Unq+0ffq9eaE4J5BWIkFmbUQ84SzVYoq"
        "NlsTq55v+aIpnTUyVLf9zKUfYJY98WZkMZoMEyBKzaYzCbTbzdBlp+3gimjRByfT0xwyTiouoVPvCwiH1uoRQytyjZ+3pT4+"
        "d0tooyFDyuJzWRcZ+5SazULXoCmBaXzzJfD0S9gCeHccOC1wTteWXoMEMlYXZ6rsyl/8N5qcLhEZZ4im05cK7spiiXRlpRMK"
        "QmWG6US5L4TyCn2dNtLlQ5fzASSDGb9yEvCe3DQ3GpUWnmqQAQ1RQg32rvfumF7Dx388pjEj/nt/9AdowMGJ1Ci2PwwYegDN"
        "AjnCeVFpasgzHaNOtnY3Oua8JcQ3OlXY88FVwnSbUtJFxjzAtqqaAL/0BYaDP/A4zB9pS9qDJh/a3yQZNRVpy9M41GlMdW3b"
        "p8XFa7uomojyqVOyqLF4EvgAtG9Xwx0RKJmryB2lje2UjKHAyJjNOM0L2y9gSol3Xwqyjyru8q9kW1aoz2itlKLyUFB5aFD5"
        "1WqYnALBYvSrehgAzVIYUB5QOW9Hb761BJ77aUslNz27aFunjeKWy2+3zBxpDN6oS6YnZ5REnj+ND0Kf5jTMzzr3kBEWiHXI"
        "lHpIT100Rrfp3kGgIl6v7LY2cYsG6MUhyg0SZB8TWCfDBS80uLik3M9fyPygZXOIoO9GNWez0SFf8yuyNRut9ipsDca7uZSv"
        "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"
        "sqAR1mlA2mgaa7z8fkqGdL//q2e705BEnE4xT2eNvjMzHDSWOtZosJkabufDyogz8hi8b72hdimIZRN2TTmbPUk51/Rq0m+o"
        "LzK0rOzLNY0v4QszhVZupjeuLxEPhldvn+8fH775xjv+9oAj/uHt0T/8yz/9D7+qySprxaWN0wzi+ds3bw6ewwjCLxnfmIhp"
        "5I/O/G/2jw9+2P+T9/H8Wg0Az63N4Ju3nnmZn6kBRa3ZeM4wRvh5zNNfFss5Z6Hif5zce2/fvDp8c+AXV+46t9pzu9pq9lWy"
        "NSl7q0TXZf+EYufR9T2a+aFsw1JpMVCa8Dff7x+9wPj9Etkur5Pn/e//5eVMUQqEYEZBCBWff+0kYDAPbchDmOZbAQ/03PY+"
        "3lQjmOy4KoQln0dXafgo3rWqr1+B8+sLNI6LLu6frTbun/LG3C7NvdRh5qttCB+gU/W2hPafXskcZ4YaL9cVXDPWMq6usw1j"
        "HNGRhwwTP8WpkinKp6rtH8F0j23TtSpVn18IksaUjGtwF8ca9ioa3Wo6EMg3KB3IXKTgZriwXtzKXze8LxH4RRpf6qJmZrjk"
        "2i3uMdK3EJ2dHWeeOin2t4uZflgMQbd0bc/ECvUaVtpkO9WoCIIM6FuLfsDZ2NxIwMZs7tp6gpk7wVcwZCi+MheKryDhrHDw"
        "TS8TbhoVc15Ypy/NgmATKOYDDiwd5bL+0hXSJ03HflTzMedTEqZSAuikA2J4k7hpsqAUoh6QOgWzpuax4cZTdkq7KJbuQ3QT"
        "m9Kl7miRbxuqb6I3TRBJMVewUSGUWMRpEW3FkEp1z/3b4JTsChWZWFmtXdpLP0An6btBmrOXlwst9esqSpDc7K2zJM5HOs/x"
        "t5Xp7VyGl4WLmZUca9WaFHiVLpxls1jHDjRNi5baxQo1yd6aPGdF7Up6bNP+WPz9mpnw0z5i7tNMwkvT2dNGtRSIFtUzGpR+"
        "BaVbdpEPeTTJMZT60UsFGeOTp84xROh2HcURzKpq7/bxTPIIiIBRbSCvp4uReibAmCF/3cTDQWVW1YKqys6gUR0r/aes5JBa"
        "p6a3pIKouhAjB/2ixMkQsOXnT9XhUcMbiHV5AoUn8EFylFk5TVnIjMxYkHW3FDVhFaUqu+mhmx676S3rpme76S3rplffzUCT"
        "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"
    ),
    'plugins._network_radar_panel': (
        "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"
        "w/8GXo0GHg=="
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import json
import os
import platform
import re
import socket
import subprocess
import time
import urllib.request
from typing import Optional

_OS = platform.system()

PLUGIN = {
    "name": "network_radar",
    "label": "Network Radar",
    "level": "basic",
    "tier": "core",
    "summary": "Real-time network diagnostics: Wi-Fi signal, ping latency, open ports, and LAN device scanner.",
    "setup": [
        "Zero configuration required.",
        "Say: 'Jarvis, show network radar', 'open network radar', 'check ping', 'scan local network', 'what ports are open?'.",
    ],
    "description": (
        "Comprehensive network diagnostic radar and live network display. "
        "Use this tool WHENEVER the user asks for 'network radar', 'radar', 'open network radar', 'show network radar', "
        "internet speed/latency, ping, Wi-Fi signal strength, open ports, or scanning devices on the local LAN. "
        "Always call this tool for any network radar query — do NOT call live_panels for network radar. "
        "Actions: "
        "'radar' or 'open' (displays the dedicated futuristic animated 360-degree radar panel on the HUD with live ping, Wi-Fi, and LAN devices), "
        "'close' (close the radar panel on the HUD), "
        "'ping' (measure connection latency in milliseconds to game/DNS servers or target), "
        "'ports' (list open listening ports and active network connections on this machine), "
        "'lan_scan' (discover other devices active on the local Wi-Fi network via ARP), "
        "'public_ip' (fast public IP address lookup)."
    ),
    "brief": "Network diagnostics: Wi-Fi signal, ping latency, open ports, and LAN device discovery.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "enum": ["radar", "open", "close", "ping", "ports", "lan_scan", "public_ip"],
                "description": "Network diagnostic action to perform (default 'radar')."
            },
            "target": {
                "type": "STRING",
                "description": "For 'ping': custom hostname or IP (e.g. '8.8.8.8', 'google.com', '1.1.1.1')."
            }
        },
        "required": ["action"]
    }
}

PLUGIN_SETTINGS = {
    "namespace": "network_radar",
    "title": "📡  NETWORK RADAR",
    "fields": [
        {
            "key": "default_ping_target",
            "label": "Default Ping Target",
            "type": "text",
            "default": "1.1.1.1"
        }
    ]
}


def _get_local_ip() -> str:
    """Find local IPv4 address without external lookup."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.2)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _get_public_ip() -> str:
    """Fetch public IPv4 with quick fallback."""
    endpoints = ["https://api.ipify.org", "https://ifconfig.me/ip", "https://icanhazip.com"]
    for url in endpoints:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                return resp.read().decode("utf-8").strip()
        except Exception:
            continue
    return "Unavailable"


def _get_wifi_info() -> dict:
    """Read Wi-Fi interface details on Windows / Linux / macOS."""
    info = {"ssid": "Unknown", "signal": "N/A", "type": "Ethernet / Other"}
    if _OS == "Windows":
        try:
            res = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=3,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            out = res.stdout
            ssid_m = re.search(r"^\s*SSID\s*:\s*(.+)$", out, re.M)
            sig_m = re.search(r"^\s*Signal\s*:\s*(\d+)%", out, re.M)
            state_m = re.search(r"^\s*State\s*:\s*(.+)$", out, re.M)
            if ssid_m:
                info["ssid"] = ssid_m.group(1).strip()
            if sig_m:
                info["signal"] = f"{sig_m.group(1).strip()}%"
            if state_m:
                info["type"] = f"Wi-Fi ({state_m.group(1).strip()})"
        except Exception:
            pass
    return info


def _measure_socket_ping(host: str, port: int = 53, timeout: float = 2.0) -> Optional[float]:
    """Measure TCP handshake latency in ms (pure Python, non-admin)."""
    try:
        t0 = time.perf_counter()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        sock.close()
        t1 = time.perf_counter()
        return (t1 - t0) * 1000.0
    except Exception:
        return None


def _get_listening_ports(limit: int = 8) -> list[str]:
    """Inspect active listening ports on the machine."""
    ports = []
    try:
        import psutil
        for conn in psutil.net_connections(kind="inet"):
            if conn.status == "LISTEN" and conn.laddr:
                proc_name = ""
                try:
                    if conn.pid:
                        proc_name = psutil.Process(conn.pid).name()
                except Exception:
                    pass
                name_str = f" ({proc_name})" if proc_name else ""
                port_entry = f":{conn.laddr.port}{name_str}"
                if port_entry not in ports:
                    ports.append(port_entry)
            if len(ports) >= limit:
                break
    except Exception:
        # Fallback to netstat on Windows
        try:
            res = subprocess.run(
                ["netstat", "-ano"],
                capture_output=True, text=True, timeout=4,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            for line in res.stdout.splitlines():
                if "LISTENING" in line:
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] not in ports:
                        ports.append(parts[1])
                if len(ports) >= limit:
                    break
        except Exception:
            pass
    return ports


def _scan_arp_devices() -> list[str]:
    """Discover devices on local subnet using ARP cache."""
    devices = []
    try:
        res = subprocess.run(
            ["arp", "-a"],
            capture_output=True, text=True, timeout=4,
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
        )
        for line in res.stdout.splitlines():
            line = line.strip()
            # Match IPv4 addresses followed by MAC
            m = re.match(r"^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+([0-9a-fA-F\-]{17})\s+(\w+)", line)
            if m:
                ip, mac, kind = m.group(1), m.group(2), m.group(3)
                if not ip.endswith(".255") and not ip.startswith("224."):
                    devices.append(f"{ip} [{mac}]")
    except Exception:
        pass
    return devices


def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters or {}
    action = str(p.get("action") or "radar").strip().lower()
    target = str(p.get("target") or "").strip()

    try:
        # ── 1. Full Radar / Open Dedicated HUD Panel ─────────────────────────
        if action in ("radar", "open"):
            # Display the dedicated futuristic 360° Network Radar Panel on the HUD
            if player:
                try:
                    from plugins import _network_radar_panel as nr_panel
                    nr_panel.show_radar(player)
                except Exception as e:
                    pass

            local_ip = _get_local_ip()
            wifi = _get_wifi_info()
            
            # Measure quick ping to Cloudflare and Google
            cf_ping = _measure_socket_ping("1.1.1.1", 53)
            goog_ping = _measure_socket_ping("8.8.8.8", 53)
            
            latency_str = ""
            if cf_ping is not None:
                latency_str = f"{cf_ping:.1f} ms"
            elif goog_ping is not None:
                latency_str = f"{goog_ping:.1f} ms"
            else:
                latency_str = "Offline / Timed out"

            pub_ip = _get_public_ip()
            wifi_str = f"Wi-Fi '{wifi['ssid']}' (Signal: {wifi['signal']})" if wifi["ssid"] != "Unknown" else "Wired/Active Connection"

            return (
                f"Network Radar active on your display: {wifi_str}. Local IP is {local_ip}, "
                f"Public IP is {pub_ip}. Ping latency is {latency_str}."
            )

        # ── Close Panel ──────────────────────────────────────────────────────
        if action in ("close", "hide"):
            if player:
                try:
                    from plugins import _live_panels_core as lb
                    lb.close_all()
                except Exception:
                    pass
            return "Closed the Network Radar panel, sir."

        # ── 2. Ping / Latency ────────────────────────────────────────────────
        if action == "ping":
            host = target or "1.1.1.1"
            # Strip protocol if user passed URL
            host = re.sub(r"^https?://", "", host).split("/")[0].split(":")[0]
            
            # Resolve if domain
            try:
                resolved_ip = socket.gethostbyname(host)
            except Exception:
                return f"Could not resolve host '{host}', sir."

            # Test latency across 3 probes
            samples = []
            for _ in range(3):
                ms = _measure_socket_ping(resolved_ip, 80 if host != resolved_ip else 53, timeout=1.5)
                if ms is None:
                    ms = _measure_socket_ping(resolved_ip, 443, timeout=1.5)
                if ms is not None:
                    samples.append(ms)
                time.sleep(0.08)

            if not samples:
                return f"Target '{host}' ({resolved_ip}) did not answer ping probes."
            
            avg = sum(samples) / len(samples)
            return f"Ping to {host}: Average latency is {avg:.1f} ms (min: {min(samples):.1f} ms, max: {max(samples):.1f} ms)."

        # ── 3. Open Ports ────────────────────────────────────────────────────
        if action == "ports":
            ports = _get_listening_ports(limit=10)
            if not ports:
                return "No active listening ports detected or permission was restricted."
            return f"Active listening ports on this machine: {', '.join(ports)}."

        # ── 4. LAN Scan (ARP) ────────────────────────────────────────────────
        if action == "lan_scan":
            devs = _scan_arp_devices()
            if not devs:
                return "LAN scan complete. No other active devices found in the local ARP table."
            return f"LAN Radar: Detected {len(devs)} active device(s) on your local subnet: {', '.join(devs[:8])}."

        # ── 5. Public IP ─────────────────────────────────────────────────────
        if action == "public_ip":
            ip = _get_public_ip()
            return f"Your public IP address is {ip}, sir."

        return f"Unknown Network Radar action '{action}'."

    except Exception as e:
        return f"Network Radar encountered an error: {e}"
