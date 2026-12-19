"""core/smartplug.py — SSRF-safe smart plug adapters for remote PC power-on.

Supported kinds (zero third-party broker required):
  - tuya          (user's own Tuya IoT developer keys + data centre)
  - shelly        (Shelly Cloud API)
  - switchbot     (SwitchBot OpenAPI v1.1)
  - homeassistant (public HTTPS Home Assistant REST API)
  - alexa         (Voice Monkey API v3 triggers)
  - link          (generic public webhook ON/OFF URLs)
  - app           (manual instructions for the plug's own mobile app)
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

KINDS = ("tuya", "shelly", "switchbot", "homeassistant", "alexa", "link", "app")
TUYA_REGIONS = {
    "eu": "https://openapi.tuyaeu.com",
    "eu-w": "https://openapi-weaz.tuyaeu.com",
    "us": "https://openapi.tuyaus.com",
    "us-e": "https://openapi-ueaz.tuyaus.com",
    "in": "https://openapi.tuyain.com",
    "cn": "https://openapi.tuyacn.com",
    "sg": "https://openapi-sg.iotbing.com",
}
_HA_ENTITY_RE = re.compile(r"^(switch|input_boolean|light|fan)\.[a-z0-9_]{1,128}$")
_VM_DEV_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_VM_TOK_RE = re.compile(r"^[A-Za-z0-9_-]{16,256}$")


class PlugError(RuntimeError):
    def __init__(self, code: str, detail: str = ""):
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


def public_target(host: str, port: int = 443) -> list[tuple]:
    """Resolve `host` and refuse any private/loopback/link-local IP (SSRF guard)."""
    h = (host or "").strip().lower()
    if not h or h == "localhost" or h.endswith((".local", ".lan", ".home", ".internal")):
        raise PlugError("private", "not an internet address")
    try:
        infos = socket.getaddrinfo(h, port, type=socket.SOCK_STREAM)
    except OSError as e:
        raise PlugError("net", f"the address does not resolve ({e})") from e
    if not infos:
        raise PlugError("net", "the address does not resolve")
    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError as e:
            raise PlugError("private", "invalid IP") from e
        if not ip.is_global:
            raise PlugError("private", f"{ip_str} is not a public internet address")
    return infos


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise PlugError("refused", f"redirect blocked (HTTP {code})")


def _http_pinned(method: str, url: str, headers: dict | None = None,
                 body: bytes | None = None, timeout: float = 10.0) -> tuple[int, str]:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise PlugError("setup", "invalid URL scheme")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    infos = public_target(parts.hostname, port)
    fam, kind, proto, _c, addr = infos[0]
    raw_sock = socket.socket(fam, kind, proto)
    raw_sock.settimeout(timeout)
    raw_sock.connect(addr)
    if parts.scheme == "https":
        ctx = ssl.create_default_context()
        sock = ctx.wrap_socket(raw_sock, server_hostname=parts.hostname)
        conn = http.client.HTTPSConnection(parts.hostname, port=port, timeout=timeout, context=ctx)
    else:
        sock = raw_sock
        conn = http.client.HTTPConnection(parts.hostname, port=port, timeout=timeout)
    conn.sock = sock
    path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    hdrs = dict(headers or {})
    hdrs.setdefault("Host", parts.netloc)
    hdrs.setdefault("Connection", "close")
    try:
        conn.request(method.upper(), path, body=body, headers=hdrs)
        resp = conn.getresponse()
        text = resp.read(65536).decode("utf-8", "replace")
        return int(resp.status), text
    except PlugError:
        raise
    except Exception as e:
        raise PlugError("net", str(e)) from e
    finally:
        conn.close()


def _http(method: str, url: str, headers: dict | None = None, body: bytes | None = None,
          timeout: float = 10.0, public_only: bool = True) -> tuple[int, str]:
    if public_only:
        return _http_pinned(method, url, headers=headers, body=body, timeout=timeout)
    req = urllib.request.Request(url, data=body, method=method.upper(), headers=headers or {})
    opener = urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(req, timeout=timeout) as resp:
            return int(resp.status), resp.read(65536).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return int(e.code), e.read(65536).decode("utf-8", "replace")
    except PlugError:
        raise
    except Exception as e:
        raise PlugError("net", str(e)) from e


def tuya_sign(access_id: str, secret: str, ts_ms: str, method: str, path: str,
              body: str = "", token: str = "", nonce: str = "") -> str:
    content_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
    string_to_sign = f"{method.upper()}\n{content_hash}\n\n{path}"
    payload = f"{access_id}{token}{ts_ms}{nonce}{string_to_sign}"
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest().upper()


def _tuya_switch(cfg: dict, on: bool, timeout: float) -> None:
    base = TUYA_REGIONS.get(str(cfg.get("region") or "").lower())
    aid = str(cfg.get("access_id") or "").strip()
    sec = str(cfg.get("access_secret") or "").strip()
    did = str(cfg.get("device_id") or "").strip()
    code = str(cfg.get("code") or "switch_1").strip()
    if not (base and aid and sec and did):
        raise PlugError("setup", "missing Tuya credentials or device_id")
    ts = str(int(time.time() * 1000))
    tok_path = "/v1.0/token?grant_type=1"
    st, raw = _http("GET", base + tok_path, headers={
        "client_id": aid, "t": ts, "sign_method": "HMAC-SHA256",
        "sign": tuya_sign(aid, sec, ts, "GET", tok_path),
    }, timeout=timeout)
    doc = json.loads(raw) if raw else {}
    token = ((doc.get("result") or {}).get("access_token") or "")
    if st != 200 or not token:
        raise PlugError("keys", doc.get("msg") or f"HTTP {st}")
    cmd_path = f"/v1.0/iot-03/devices/{did}/commands"
    body = json.dumps({"commands": [{"code": code, "value": bool(on)}]})
    ts2 = str(int(time.time() * 1000))
    st2, raw2 = _http("POST", base + cmd_path, headers={
        "client_id": aid, "access_token": token, "t": ts2, "sign_method": "HMAC-SHA256",
        "sign": tuya_sign(aid, sec, ts2, "POST", cmd_path, body=body, token=token),
        "Content-Type": "application/json",
    }, body=body.encode("utf-8"), timeout=timeout)
    doc2 = json.loads(raw2) if raw2 else {}
    if st2 != 200 or not doc2.get("success"):
        raise PlugError("permission", doc2.get("msg") or f"HTTP {st2}")


def _shelly_switch(cfg: dict, on: bool, timeout: float) -> None:
    host = str(cfg.get("host") or "").strip().rstrip("/")
    key = str(cfg.get("auth_key") or "").strip()
    did = str(cfg.get("device_id") or "").strip()
    ch = int(cfg.get("channel") or 0)
    if not (host.startswith("https://") and host.endswith(".shelly.cloud") and key and did):
        raise PlugError("setup", "invalid Shelly Cloud settings")
    body = urllib.parse.urlencode({"id": did, "auth_key": key, "channel": ch, "turn": "on" if on else "off"}).encode()
    st, raw = _http("POST", f"{host}/device/relay/control",
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    body=body, timeout=timeout)
    if st != 200 or '"isok":true' not in raw.replace(" ", "").lower():
        raise PlugError("answer", f"HTTP {st}: {raw[:120]}")


def _switchbot_switch(cfg: dict, on: bool, timeout: float) -> None:
    tok = str(cfg.get("token") or "").strip()
    sec = str(cfg.get("secret") or "").strip()
    did = str(cfg.get("device_id") or "").strip()
    if not (tok and sec and did):
        raise PlugError("setup", "missing SwitchBot credentials")
    t_ms = str(int(time.time() * 1000))
    nonce = str(int(time.time() * 1e6))
    sig = base64.b64encode(hmac.new(sec.encode(), f"{tok}{t_ms}{nonce}".encode(), hashlib.sha256).digest()).decode()
    body = json.dumps({"command": "turnOn" if on else "turnOff", "parameter": "default", "commandType": "command"}).encode()
    st, raw = _http("POST", f"https://api.switch-bot.com/v1.1/devices/{did}/commands",
                    headers={"Authorization": tok, "sign": sig, "t": t_ms, "nonce": nonce,
                             "Content-Type": "application/json"},
                    body=body, timeout=timeout)
    if st != 200:
        raise PlugError("answer", f"HTTP {st}: {raw[:120]}")


def _ha_switch(cfg: dict, on: bool, timeout: float) -> None:
    url = str(cfg.get("url") or "").strip().rstrip("/")
    tok = str(cfg.get("token") or "").strip()
    ent = str(cfg.get("entity_id") or "").strip()
    if not (url.startswith("https://") and tok and _HA_ENTITY_RE.match(ent)):
        raise PlugError("setup", "invalid Home Assistant plug settings")
    domain = ent.split(".", 1)[0]
    svc = "turn_on" if on else "turn_off"
    body = json.dumps({"entity_id": ent}).encode()
    st, raw = _http("POST", f"{url}/api/services/{domain}/{svc}",
                    headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
                    body=body, timeout=timeout)
    if st not in (200, 201):
        raise PlugError("answer", f"HTTP {st}: {raw[:120]}")


def _alexa_switch(cfg: dict, on: bool, timeout: float) -> None:
    tok = str(cfg.get("token") or "").strip()
    dev = str(cfg.get("on_device" if on else "off_device") or "").strip()
    if not _VM_TOK_RE.match(tok) or not _VM_DEV_RE.match(dev):
        raise PlugError("setup", "invalid Voice Monkey token or device ID")
    st, raw = _http("GET", f"https://api-v3.voicemonkey.io/trigger?token={urllib.parse.quote(tok)}&device={urllib.parse.quote(dev)}",
                    timeout=timeout)
    if st != 200:
        raise PlugError("answer", f"HTTP {st}: {raw[:120]}")


def _link_switch(cfg: dict, on: bool, timeout: float) -> None:
    url = str(cfg.get("on_url" if on else "off_url") or "").strip()
    if not url.startswith(("http://", "https://")):
        raise PlugError("setup", "webhook URL must start with http:// or https://")
    st, _ = _http("GET", url, timeout=timeout, public_only=True)
    if not (200 <= st < 400):
        raise PlugError("answer", f"HTTP {st}")


def switch(cfg: dict, on: bool, timeout: float = 12.0) -> str:
    kind = str((cfg or {}).get("kind") or "").strip().lower()
    if kind == "app":
        return "Switch the smart plug OFF, wait 10 seconds, then ON in the plug's own app."
    dispatch = {
        "tuya": _tuya_switch,
        "shelly": _shelly_switch,
        "switchbot": _switchbot_switch,
        "homeassistant": _ha_switch,
        "alexa": _alexa_switch,
        "link": _link_switch,
    }
    fn = dispatch.get(kind)
    if fn is None:
        raise PlugError("setup", f"unsupported plug kind: {kind!r}")
    fn(cfg, bool(on), timeout)
    return f"Smart plug ({kind}) switched {'ON' if on else 'OFF'}."
