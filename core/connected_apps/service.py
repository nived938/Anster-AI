"""core/connected_apps/service.py — lifecycle manager for MCP Connected Apps."""
from __future__ import annotations

import time

from core.connected_apps import oauth, registry, runtime, store


def probe(candidate: dict) -> dict:
    """Detect whether an MCP candidate uses OAuth browser sign-in, API key, no auth, or local runtime."""
    return oauth.probe_auth(candidate)


def overview() -> list[dict]:
    out = []
    for row in store.list_apps():
        out.append({
            "key": row["key"],
            "title": row.get("title", row["key"]),
            "kind": row.get("kind", "remote"),
            "source": row.get("source", ""),
            "auth_mode": row.get("auth_mode", ""),
            "state": row.get("state", "new"),
            "error": row.get("error", ""),
            "actions": len(row.get("tools") or []),
            "always": list(row.get("always") or []),
            "enabled": bool(row.get("enabled", True)),
        })
    return out


def add(candidate: dict, token: str = "", auth_mode: str = "") -> dict:
    existing = {r["key"] for r in store.list_apps()}
    key = store.make_key(candidate.get("title") or "app", existing)
    entry = {
        "title": str(candidate.get("title") or key),
        "kind": str(candidate.get("kind") or "remote"),
        "source": str(candidate.get("source") or ""),
        "command": str(candidate.get("command") or ""),
        "args": list(candidate.get("args") or []),
        "headers": dict(candidate.get("headers") or {}),
        "auth_mode": str(auth_mode or candidate.get("auth_mode") or ""),
        "enabled": True,
        "state": "new",
        "error": "",
        "tools": [],
        "always": [],
    }
    secrets_map = {"token": token} if token else None
    saved = store.save(key, entry, secrets_map=secrets_map)
    return {"key": key, **saved}


def add_from_json(raw: str) -> list[dict]:
    entries = registry.parse_mcp_servers_json(raw)
    return [add(e) for e in entries]


def sign_in_and_connect(key: str, meta: dict | None = None, on_url=None) -> dict:
    """Run OAuth 2.1 PKCE browser sign-in, save tokens protected, then list tools."""
    entry = store.get(key)
    if not entry:
        raise runtime.AppError("not-found", f"App '{key}' not found.")
    try:
        tok_data = oauth.authorize_in_browser(
            str(entry.get("source") or ""),
            app_title=str(entry.get("title") or key),
            meta=meta,
            on_url=on_url,
        )
    except Exception as e:
        entry["state"] = "signin"
        entry["auth_mode"] = "oauth"
        entry["error"] = str(e)
        store.save(key, entry)
        return {"ok": False, "key": key, "state": "signin", "error": str(e)}

    entry["auth_mode"] = "oauth"
    entry["oauth_meta"] = tok_data.get("oauth_meta") or {}
    entry["token_expires_at"] = float(tok_data.get("expires_at") or 0)
    secrets_map = {"token": tok_data["access_token"]}
    if tok_data.get("refresh_token"):
        secrets_map["refresh_token"] = tok_data["refresh_token"]
    store.save(key, entry, secrets_map=secrets_map)
    return connect(key)


def connect(key: str) -> dict:
    entry = store.get(key)
    if not entry:
        raise runtime.AppError("not-found", f"App '{key}' not found.")
    tok = store.reveal_secret(key, "token")
    # Refresh OAuth token silently when expired.
    exp = float(entry.get("token_expires_at") or 0)
    if entry.get("auth_mode") == "oauth" and exp and time.time() >= exp:
        rtok = store.reveal_secret(key, "refresh_token")
        if rtok and entry.get("oauth_meta"):
            try:
                ref = oauth.refresh_access_token(rtok, entry["oauth_meta"])
                tok = ref["access_token"]
                entry["token_expires_at"] = float(ref.get("expires_at") or 0)
                store.save(key, entry, secrets_map={"token": tok, "refresh_token": ref.get("refresh_token", rtok)})
            except Exception:
                tok = ""
    try:
        tools = runtime.list_tools(entry, bearer_token=tok)
        entry["tools"] = tools
        entry["state"] = "connected"
        entry["error"] = ""
        store.save(key, entry)
        return {"ok": True, "key": key, "actions": len(tools)}
    except runtime.NeedsSignIn as e:
        entry["state"] = "signin"
        entry["error"] = str(e)
        store.save(key, entry)
        return {"ok": False, "key": key, "state": "signin", "error": str(e)}
    except runtime.AppError as e:
        entry["state"] = "error"
        entry["error"] = str(e)
        store.save(key, entry)
        return {"ok": False, "key": key, "state": "error", "error": str(e)}


def remove(key: str) -> bool:
    return store.remove(key)


def summary() -> str:
    """Short comma-separated summary of connected apps for the tool description."""
    parts = []
    for a in overview():
        if a.get("enabled") and a.get("state") == "connected":
            parts.append(f"{a['title']} ({a['actions']} actions)")
        elif a.get("enabled"):
            parts.append(f"{a['title']} ({a['state']})")
    return ", ".join(parts)


def find_app(name: str) -> tuple[str, dict] | tuple[None, None]:
    needle = (name or "").strip().casefold()
    for row in store.list_apps():
        if needle == row["key"].casefold() or needle == str(row.get("title", "")).casefold():
            return row["key"], row
    for row in store.list_apps():
        if needle and needle in str(row.get("title", "")).casefold():
            return row["key"], row
    return None, None
