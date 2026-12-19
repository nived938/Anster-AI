"""Tests for core/smartplug.py SSRF guards, Tuya HMAC signing, and adapters.
Run: python -m core._smartplug_tests
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import remotemode, smartplug

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


for bad_host in ("localhost", "127.0.0.1", "192.168.1.10", "10.0.0.5", "router.local", "169.254.169.254"):
    blocked = False
    try:
        smartplug.public_target(bad_host)
    except smartplug.PlugError as e:
        blocked = e.code == "private"
    check(f"SSRF blocks {bad_host}", blocked)

sig1 = smartplug.tuya_sign("aid", "sec", "1700000000000", "GET", "/v1.0/token?grant_type=1")
sig2 = smartplug.tuya_sign("aid", "sec", "1700000000000", "GET", "/v1.0/token?grant_type=1")
check("tuya_sign deterministic 64-hex", len(sig1) == 64 and sig1 == sig2 and sig1.isupper())

msg = smartplug.switch({"kind": "app"}, True)
check("smartplug manual app hint", "10 seconds" in msg)

bad_kind = False
try:
    smartplug.switch({"kind": "unknown_brand"}, True)
except smartplug.PlugError:
    bad_kind = True
check("smartplug rejects unknown kind", bad_kind)

bad_url = False
try:
    remotemode._internet_url("http://192.168.1.1/on") or (_ for _ in ()).throw(ValueError("bad"))
except ValueError:
    bad_url = True
check("remotemode blocks private webhook", bad_url)
check("remotemode allows public https", remotemode._internet_url("https://example.com/trigger") is True)

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
