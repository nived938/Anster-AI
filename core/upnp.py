"""core/upnp.py — UPnP IGD router discovery and CGNAT / double-NAT probe."""
from __future__ import annotations

import ipaddress
import socket
import urllib.request


def _ssdp_locations(timeout: float = 2.0) -> list[str]:
    msg = (
        "M-SEARCH * HTTP/1.1\r\n"
        "HOST: 239.255.255.250:1900\r\n"
        'MAN: "ssdp:discover"\r\n'
        "MX: 1\r\n"
        "ST: urn:schemas-upnp-org:device:InternetGatewayDevice:1\r\n\r\n"
    ).encode("ascii")
    found: list[str] = []
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.settimeout(timeout)
    try:
        sock.sendto(msg, ("239.255.255.250", 1900))
        while True:
            try:
                data, _ = sock.recvfrom(4096)
            except socket.timeout:
                break
            text = data.decode("utf-8", "ignore")
            for line in text.splitlines():
                if line.lower().startswith("location:"):
                    url = line.split(":", 1)[1].strip()
                    if url and url not in found:
                        found.append(url)
    except OSError:
        pass
    finally:
        sock.close()
    return found


def is_cgnat(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return ip in ipaddress.ip_network("100.64.0.0/10")


def probe(timeout: float = 2.5) -> dict:
    """Return basic router UPnP presence and external-reachability status."""
    locs = _ssdp_locations(timeout=timeout)
    external_ip = ""
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=3.0) as resp:
            external_ip = resp.read().decode("ascii", "ignore").strip()
    except Exception:
        pass
    return {
        "upnp_found": bool(locs),
        "locations": locs[:5],
        "external_ip": external_ip,
        "cgnat": is_cgnat(external_ip) if external_ip else False,
    }
