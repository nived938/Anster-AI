"""core/connected_apps/oauth.py — MCP Auth Discovery (RFC 9728 / RFC 8414) +
OAuth 2.1 PKCE (S256) with Dynamic Client Registration (RFC 7591) & loopback callback.

Automatically detects whether an MCP server uses:
  - 'oauth'  : browser sign-in (Supabase, Canva, Notion, GitHub, Figma, etc.)
  - 'key'    : API key / bearer token (401/403 without OAuth metadata)
  - 'none'   : open endpoint requiring no authentication
  - 'local'  : local stdio runtime (npx / uvx / docker)
  - 'unknown': unreachable right now
"""
from __future__ import annotations

import base64
import hashlib
import html
import http.server
import json
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from typing import Callable

_UA = "jarvis-connected-apps/1"
_INIT_BODY = json.dumps({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "JARVIS", "version": "1.0"},
    },
}).encode("utf-8")


def _extract_resource_metadata_url(www_auth: str) -> str:
    m = re.search(r'resource_metadata\s*=\s*"([^"]+)"', www_auth or "", re.I)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'resource_metadata\s*=\s*([^\s,]+)', www_auth or "", re.I)
    return m2.group(1).strip() if m2 else ""


def _fetch_json(url: str, timeout: float = 8.0) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            doc = json.loads(resp.read().decode("utf-8", errors="replace"))
            return doc if isinstance(doc, dict) else None
    except Exception:
        return None


def _post_form(url: str, data: dict, timeout: float = 12.0) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "User-Agent": _UA,
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"HTTP {e.code}: {raw}") from e


def _post_json(url: str, payload: dict, timeout: float = 12.0) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "User-Agent": _UA,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"HTTP {e.code}: {raw}") from e


def discover_oauth(mcp_url: str, www_auth: str = "", timeout: float = 8.0) -> dict | None:
    """Resolve RFC 9728 protected resource & RFC 8414 authorization server metadata."""
    u = urllib.parse.urlsplit(mcp_url)
    origin = f"{u.scheme}://{u.netloc}"
    path = u.path.rstrip("/")

    prm_candidates = []
    from_hdr = _extract_resource_metadata_url(www_auth)
    if from_hdr:
        prm_candidates.append(from_hdr)
    if path:
        prm_candidates.append(f"{origin}/.well-known/oauth-protected-resource{path}")
    prm_candidates.append(f"{origin}/.well-known/oauth-protected-resource")

    prm = None
    prm_url = ""
    for cand in prm_candidates:
        doc = _fetch_json(cand, timeout=timeout)
        if isinstance(doc, dict) and doc.get("authorization_servers"):
            prm = doc
            prm_url = cand
            break

    auth_servers = list((prm or {}).get("authorization_servers") or [])
    if not auth_servers:
        auth_servers = [origin]

    for as_url in auth_servers:
        base = str(as_url).rstrip("/")
        au = urllib.parse.urlsplit(base)
        as_origin = f"{au.scheme}://{au.netloc}"
        as_path = au.path.rstrip("/")
        meta_urls = [
            f"{base}/.well-known/oauth-authorization-server",
            f"{as_origin}/.well-known/oauth-authorization-server{as_path}" if as_path else "",
            f"{base}/.well-known/openid-configuration",
            f"{as_origin}/.well-known/openid-configuration",
        ]
        for mu in meta_urls:
            if not mu:
                continue
            doc = _fetch_json(mu, timeout=timeout)
            if isinstance(doc, dict) and doc.get("authorization_endpoint") and doc.get("token_endpoint"):
                return {
                    "resource": (prm or {}).get("resource") or mcp_url,
                    "resource_metadata": prm_url,
                    "resource_name": (prm or {}).get("resource_name") or "",
                    "authorization_server": base,
                    "authorization_endpoint": doc["authorization_endpoint"],
                    "token_endpoint": doc["token_endpoint"],
                    "registration_endpoint": doc.get("registration_endpoint") or "",
                    "scopes_supported": list((prm or {}).get("scopes_supported") or doc.get("scopes_supported") or []),
                    "code_challenge_methods": list(doc.get("code_challenge_methods_supported") or ["S256"]),
                }
    return None


def probe_auth(entry: dict, timeout: float = 8.0) -> dict:
    """Inspect how an MCP server expects the user to authenticate."""
    if str(entry.get("kind") or "remote") == "local":
        return {"mode": "local", "runtime": entry.get("runtime") or entry.get("command") or "local"}

    url = str(entry.get("source") or "").strip()
    if not url.startswith("https://"):
        return {"mode": "key", "detail": "URL must start with https://"}

    req = urllib.request.Request(
        url,
        data=_INIT_BODY,
        method="POST",
        headers={
            "User-Agent": _UA,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    www_auth = ""
    status = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            if 200 <= status < 300:
                return {"mode": "none", "detail": "No sign-in required — connects directly."}
    except urllib.error.HTTPError as e:
        status = e.code
        www_auth = e.headers.get("WWW-Authenticate") or e.headers.get("www-authenticate") or ""
    except Exception as e:
        return {"mode": "unknown", "detail": str(e)}

    if status in (401, 403):
        meta = discover_oauth(url, www_auth, timeout=timeout)
        if meta:
            return {
                "mode": "oauth",
                "meta": meta,
                "supports_register": bool(meta.get("registration_endpoint")),
                "detail": (
                    "Uses browser sign-in (OAuth)."
                    if meta.get("registration_endpoint")
                    else "Uses OAuth (browser sign-in may require a client ID or API key)."
                ),
            }
        return {
            "mode": "key",
            "detail": "Needs an API key or bearer token (no browser OAuth endpoint advertised).",
        }

    # Fallback: some SSE servers reject POST initialize with 405 — still check well-known OAuth.
    meta = discover_oauth(url, www_auth, timeout=timeout)
    if meta:
        return {
            "mode": "oauth",
            "meta": meta,
            "supports_register": bool(meta.get("registration_endpoint")),
            "detail": "Uses browser sign-in (OAuth).",
        }
    return {"mode": "unknown", "detail": f"Server returned HTTP {status}."}


def _pkce_pair() -> tuple[str, str]:
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def _register_client(meta: dict, redirect_uri: str, app_name: str = "JARVIS") -> dict:
    reg_url = meta.get("registration_endpoint") or ""
    if not reg_url:
        raise RuntimeError(
            "This app does not support automatic OAuth registration — connect it with an API key instead."
        )
    payload = {
        "client_name": app_name,
        "redirect_uris": [redirect_uri],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    }
    try:
        doc = _post_json(reg_url, payload)
    except Exception:
        # Some servers default to client_secret_post; retry without forcing 'none'.
        payload.pop("token_endpoint_auth_method", None)
        doc = _post_json(reg_url, payload)
    if not doc.get("client_id"):
        raise RuntimeError("Dynamic OAuth client registration did not return a client_id.")
    return doc


def _done_page(title: str, body: str) -> bytes:
    safe_t = html.escape(title)
    safe_b = html.escape(body)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{safe_t}</title>
<style>body{{background:#030c12;color:#d6f5ff;font-family:system-ui,sans-serif;display:flex;
align-items:center;justify-content:center;height:100vh;margin:0}}
.card{{border:1px solid #167a99;background:#071822;padding:28px 34px;border-radius:8px;max-width:440px;text-align:center}}
h1{{color:#2de2ff;margin:0 0 10px;font-size:20px}}p{{color:#8fb8c9;margin:0;line-height:1.5}}</style>
</head><body><div class="card"><h1>{safe_t}</h1><p>{safe_b}</p></div></body></html>""".encode("utf-8")


def authorize_in_browser(
    mcp_url: str,
    app_title: str = "JARVIS",
    meta: dict | None = None,
    timeout: float = 180.0,
    on_url: Callable[[str], None] | None = None,
) -> dict:
    """Run full OAuth 2.1 PKCE browser sign-in against an MCP server.

    Returns dict: {access_token, refresh_token, expires_at, oauth_meta}.
    """
    info = meta or discover_oauth(mcp_url)
    if not info:
        raise RuntimeError("This app does not expose OAuth discovery metadata.")

    result: dict = {}
    done = threading.Event()
    expected_state = secrets.token_urlsafe(24)

    class _Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlsplit(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            qs = urllib.parse.parse_qs(parsed.query)
            err = (qs.get("error") or [""])[0]
            state = (qs.get("state") or [""])[0]
            code = (qs.get("code") or [""])[0]
            if err:
                result["error"] = f"Sign-in cancelled or refused ({err})."
                page = _done_page("Not signed in", f"You can close this tab and return to JARVIS. ({err})")
            elif not secrets.compare_digest(state, expected_state):
                result["error"] = "OAuth state mismatch."
                page = _done_page("Not signed in", "Security check failed. Please retry from JARVIS.")
            elif not code:
                result["error"] = "Missing authorization code."
                page = _done_page("Not signed in", "No authorization code received. Please retry from JARVIS.")
            else:
                result["code"] = code
                page = _done_page("Signed in", f"You can close this tab and go back to {app_title} in JARVIS.")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
            done.set()

        def log_message(self, _fmt, *_args):
            pass

    httpd = http.server.HTTPServer(("127.0.0.1", 0), _Handler)
    port = httpd.server_address[1]
    redirect_uri = f"http://127.0.0.1:{port}/callback"
    srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv_thread.start()

    try:
        reg = _register_client(info, redirect_uri, app_name="JARVIS")
        client_id = str(reg["client_id"])
        client_secret = str(reg.get("client_secret") or "")
        verifier, challenge = _pkce_pair()

        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "state": expected_state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        scopes = info.get("scopes_supported") or []
        if scopes:
            params["scope"] = " ".join(str(s) for s in scopes[:12])
        if info.get("resource"):
            params["resource"] = str(info["resource"])

        auth_url = f"{info['authorization_endpoint']}?{urllib.parse.urlencode(params)}"
        if callable(on_url):
            on_url(auth_url)
        webbrowser.open(auth_url, new=1)

        if not done.wait(timeout=timeout):
            raise RuntimeError("Sign-in was not finished in time. Please try again.")
        if result.get("error"):
            raise RuntimeError(result["error"])

        tok_req = {
            "grant_type": "authorization_code",
            "code": result["code"],
            "redirect_uri": redirect_uri,
            "client_id": client_id,
            "code_verifier": verifier,
        }
        if client_secret:
            tok_req["client_secret"] = client_secret
        if info.get("resource"):
            tok_req["resource"] = str(info["resource"])

        tok = _post_form(info["token_endpoint"], tok_req)
        access_token = str(tok.get("access_token") or "")
        if not access_token:
            raise RuntimeError("Token endpoint did not return an access_token.")
        expires_in = float(tok.get("expires_in") or 3600)
        return {
            "access_token": access_token,
            "refresh_token": str(tok.get("refresh_token") or ""),
            "expires_at": time.time() + max(60.0, expires_in - 60.0),
            "oauth_meta": {
                "token_endpoint": info["token_endpoint"],
                "client_id": client_id,
                "client_secret": client_secret,
                "resource": info.get("resource") or mcp_url,
            },
        }
    finally:
        try:
            httpd.shutdown()
            httpd.server_close()
        except Exception:
            pass


def refresh_access_token(refresh_tok: str, oauth_meta: dict) -> dict:
    """Exchange a saved refresh_token for a fresh access_token."""
    tok_url = str((oauth_meta or {}).get("token_endpoint") or "")
    client_id = str((oauth_meta or {}).get("client_id") or "")
    if not tok_url or not client_id or not refresh_tok:
        raise RuntimeError("Missing refresh metadata.")
    req = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_tok,
        "client_id": client_id,
    }
    if oauth_meta.get("client_secret"):
        req["client_secret"] = oauth_meta["client_secret"]
    if oauth_meta.get("resource"):
        req["resource"] = oauth_meta["resource"]
    tok = _post_form(tok_url, req)
    access_token = str(tok.get("access_token") or "")
    if not access_token:
        raise RuntimeError("Token refresh did not return an access_token.")
    expires_in = float(tok.get("expires_in") or 3600)
    return {
        "access_token": access_token,
        "refresh_token": str(tok.get("refresh_token") or refresh_tok),
        "expires_at": time.time() + max(60.0, expires_in - 60.0),
    }
