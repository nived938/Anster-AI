"""Tests for core/connected_apps/* (MCP config parsing, encrypted store, overview).
Run: python -m core._connected_apps_tests
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.connected_apps import registry, service, store

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


hits = registry.search("notion")
check("catalog search finds Notion", len(hits) == 1 and hits[0]["title"] == "Notion")
url_hits = registry.search("https://mcp.example.com/v1")
check("direct URL search works", len(url_hits) == 1 and url_hits[0]["kind"] == "remote")

parsed = registry.parse_mcp_servers_json(json.dumps({
    "mcpServers": {
        "MyDocs": {"url": "https://docs.example.com/mcp"},
        "LocalFS": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem"]},
    }
}))
check("parse mcpServers JSON", len(parsed) == 2 and parsed[0]["kind"] == "remote" and parsed[1]["kind"] == "local")

http_refused = False
try:
    registry.parse_mcp_servers_json('{"mcpServers":{"bad":{"url":"http://insecure.example.com/mcp"}}}')
except ValueError:
    http_refused = True
check("parse rejects non-https remote URL", http_refused)

with tempfile.TemporaryDirectory() as td:
    orig_path = store._path
    store._path = lambda: Path(td) / "connected_apps.json"
    try:
        added = service.add({"title": "TestApp", "kind": "remote", "source": "https://example.com/mcp"}, token="secret-tok-123")
        key = added["key"]
        check("store encrypts secret token", store.reveal_secret(key, "token") == "secret-tok-123")
        raw_txt = store._path().read_text(encoding="utf-8")
        check("raw JSON does not contain plaintext token", "secret-tok-123" not in raw_txt)
        store.add_always(key, "read_page")
        check("always allow saved", "read_page" in (store.get(key) or {}).get("always", []))
        store.clear_always(key)
        check("always allow cleared", (store.get(key) or {}).get("always") == [])
        check("service overview lists app", len(service.overview()) == 1)
        check("service remove works", service.remove(key) is True and len(service.overview()) == 0)
    finally:
        store._path = orig_path

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
