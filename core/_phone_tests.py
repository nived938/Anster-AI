"""Tests for core/phoneapp/*, core/phonegate.py, core/remotelog.py, core/remotemode.py,
core/phone_manual.py, core/park.py, core/upnp.py, and plugins/telegram_remote.py.
Run: python -m core._phone_tests
"""
from __future__ import annotations

import json
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import park, phonegate, phone_manual, remotelog, remotemode, upnp
from core.phoneapp import e2ee, lockbox, state as pstate

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


# ── E2EE X25519 + HKDF-SHA256 + ChaCha20-Poly1305 ──────────────────────────
pc_sec = e2ee.new_secret()
ph_sec = e2ee.new_secret()
pc_pub = e2ee.public_of(pc_sec)
ph_pub = e2ee.public_of(ph_sec)
ps = e2ee.random_bytes(32)
link = "lnk_test123"

k_up_pc, k_dn_pc = e2ee.derive(pc_sec, ph_pub, ps, link, pc_pub, ph_pub)
k_up_ph, k_dn_ph = e2ee.derive(ph_sec, pc_pub, ps, link, pc_pub, ph_pub)
check("e2ee keys agree", k_up_pc == k_up_ph and k_dn_pc == k_dn_ph and k_up_pc != k_dn_pc)

ch_pc = e2ee.Channel(link, "pc", k_up_pc, k_dn_pc)
ch_ph = e2ee.Channel(link, "phone", k_up_ph, k_dn_ph)
box = ch_ph.seal({"text": "hello pc"})
check("e2ee phone->pc opens", ch_pc.open(box, sender="phone") == {"text": "hello pc"})
replay_err = False
try:
    ch_pc.open(box, sender="phone")
except e2ee.BadBox:
    replay_err = True
check("e2ee replay rejected", replay_err)

box2 = ch_pc.seal({"reply": "hello phone"})
check("e2ee pc->phone opens", ch_ph.open(box2, sender="pc") == {"reply": "hello phone"})

tamper_err = False
try:
    e2ee.open_box(k_up_pc, "wrong_link", e2ee.DIR_UP, box)
except e2ee.BadBox:
    tamper_err = True
check("e2ee wrong AAD rejected", tamper_err)

enc_blob, fkey = e2ee.seal_blob(b"binary-secret-payload")
check("e2ee blob roundtrip", e2ee.open_blob(enc_blob, fkey) == b"binary-secret-payload")

# ── LockBox SQLite WAL + State DPAPI/AEAD + FastAPI routes ─────────────────
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    pstate.save_state({"link_id": link, "ok": True}, where=tmp)
    loaded = pstate.load_state(where=tmp)
    check("state sealed roundtrip", loaded.get("link_id") == link and loaded.get("ok") is True)

    lb = lockbox.LockBox(tmp, bot_token="tok_abc", owner_id=42, link_id=link,
                         pair_secret=e2ee.b64e(ps), pc_secret=pc_sec)
    try:
        app = lb.build_app()
        from fastapi.testclient import TestClient
        cli = TestClient(app)

        r_me = cli.post("/bot_bad/getMe")
        check("lockbox rejects bad token", r_me.status_code == 401)
        r_me_ok = cli.post("/bottok_abc/getMe")
        check("lockbox getMe ok", r_me_ok.status_code == 200 and r_me_ok.json()["ok"] is True)

        r_pair = cli.post("/app/pair", json={"phone_pub": e2ee.b64e(ph_pub), "pair_secret": e2ee.b64e(ps)})
        check("lockbox /app/pair ok", r_pair.status_code == 200 and r_pair.json()["link_id"] == link)

        # Reject unencrypted chat when paired
        r_plain = cli.post("/acct/brain/chat", json={"text": "unencrypted"})
        check("lockbox refuses plaintext when paired", r_plain.status_code == 400)

        # Derive client-side channel and send encrypted message
        cu, cd = e2ee.derive(ph_sec, e2ee.b64d(r_pair.json()["pc_pub"]), ps, link, pc_pub, ph_pub)
        ph_cli = e2ee.Channel(link, "phone", cu, cd)
        r_enc = cli.post("/acct/brain/chat", json={"box": ph_cli.seal({"text": "ping from app"})})
        check("lockbox encrypted chat queued", r_enc.status_code == 200 and r_enc.json()["ok"] is True)

        r_upd = cli.post("/bottok_abc/getUpdates", json={"offset": 0, "timeout": 0})
        upds = r_upd.json().get("result") or []
        check("lockbox getUpdates yields message", len(upds) == 1 and upds[0]["message"]["text"] == "ping from app")

        r_send = cli.post("/bottok_abc/sendMessage", json={"chat_id": 42, "text": "pong"})
        check("lockbox sendMessage ok", r_send.status_code == 200 and r_send.json()["ok"] is True)

        lb.push_ring("JARVIS", "Wake up call")
        # Unauthenticated /app/events must be rejected once paired
        r_ev_unauth = cli.post("/app/events", json={"since_id": 0})
        check("lockbox rejects unauth /app/events when paired", r_ev_unauth.status_code == 401)

        def _auth_hdr(scope: str) -> dict:
            ts = str(int(time.time()))
            tag = e2ee.auth_tag(cu, link, f"{ts}|{scope}")
            return {"X-Jarvis-Auth": f"{ts}.{tag}"}

        r_ping = cli.post("/app/ping")
        check("lockbox /app/ping ok", r_ping.status_code == 200 and r_ping.json()["paired"] is True)

        r_st = cli.post("/app/status", headers=_auth_hdr("/app/status"))
        check("lockbox /app/status E2EE ok", r_st.status_code == 200 and "box" in r_st.json())
        st_plain = e2ee.open_box(cd, link, "pc->phone-rpc", r_st.json()["box"])
        check("lockbox /app/status decrypts", "cpu" in st_plain and "permissions" in st_plain)

        r_ev = cli.post("/app/events", json={"since_id": 0}, headers=_auth_hdr("/app/events"))
        evs = r_ev.json().get("events") or []
        check("lockbox outbox has message + ring", len(evs) == 2 and any(e["event"] == "ring" for e in evs))
        opened_ring = ph_cli.open(next(e["box"] for e in evs if e["event"] == "ring"), sender="pc")
        check("lockbox ring decrypted on phone", opened_ring["kind"] == "ring" and opened_ring["message"] == "Wake up call")

        r_send_file = cli.post(
            "/bottok_abc/sendDocument",
            data={"chat_id": "42", "caption": "notes"},
            files={"document": ("notes.txt", b"hello file", "text/plain")},
        )
        check("lockbox sendDocument ok", r_send_file.status_code == 200)
        frows = lb.store.q("SELECT file_id, name FROM files")
        check("lockbox file persisted", len(frows) == 1 and frows[0]["name"] == "notes.txt")
        r_dl = cli.get(f"/file/bottok_abc/{frows[0]['file_id']}/notes.txt")
        check("lockbox file download ok", r_dl.status_code == 200 and r_dl.content == b"hello file")

        # E2EE phone download of sealed blob using file_key from outbox
        r_ev2 = cli.post("/app/events", json={"since_id": evs[-1]["id"]}, headers=_auth_hdr("/app/events"))
        f_ev = next(e for e in r_ev2.json()["events"] if e["event"] == "file")
        f_plain_meta = ph_cli.open(f_ev["box"], sender="pc")["file"]
        r_edl_bad = cli.get(f"/app/file/{f_plain_meta['file_id']}")
        check("lockbox rejects unauth blob download", r_edl_bad.status_code == 401)
        r_edl = cli.get(f"/app/file/{f_plain_meta['file_id']}", headers=_auth_hdr(f"/app/file/{f_plain_meta['file_id']}"))
        check("lockbox encrypted blob decrypts", r_edl.status_code == 200 and e2ee.open_blob(r_edl.content, f_plain_meta["file_key"]) == b"hello file")

        # E2EE phone -> PC file upload (voice note)
        up_blob, up_key = e2ee.seal_blob(b"voice-bytes-123")
        up_meta_box = ph_cli.seal({"kind": "voice", "name": "note.m4a", "mime": "audio/m4a", "file_key": up_key})
        r_up = cli.post(
            "/app/file/upload",
            data={"box": up_meta_box},
            files={"blob": ("note.m4a.enc", up_blob, "application/octet-stream")},
        )
        check("lockbox E2EE voice upload ok", r_up.status_code == 200 and r_up.json()["ok"] is True)
        up_fid = r_up.json()["file_id"]
        check("lockbox decrypted upload stored", lb.store.file_path(up_fid, sealed=False).read_bytes() == b"voice-bytes-123")
    finally:
        lb.store.close()

# ── phone_manual helpers ───────────────────────────────────────────────────
check("phone_manual clean_token valid", phone_manual.clean_token("12345678:AABBCCDDEEFFGGHHIIJJKKLLMMNNOOPPQQRRS") != "")
check("phone_manual clean_token rejects junk", phone_manual.clean_token("not-a-token") == "")
code = phone_manual.new_code()
check("phone_manual 6-digit code", len(code) == 6 and code.isdigit())
check("phone_manual start_link", phone_manual.start_link("@my_jarvis_bot", code) == f"https://t.me/my_jarvis_bot?start={code}")

# ── phonegate: refuse floor, confirm 2x, cancel, natural reply ─────────────
asked_msgs = []
told_msgs = []
ran_flag = {"count": 0}


def fake_ask(chat, prompt, nonce, step, total):
    asked_msgs.append((chat, prompt, nonce, step, total))


def fake_tell(chat, text):
    told_msgs.append((chat, text))


phonegate.bind(fake_ask, fake_tell)
rv_refuse = phonegate.review("computer_control", {"command": "diskpart clean && format c:"}, asked="wipe disk")
check("phonegate refuses catastrophic command", rv_refuse["verdict"] == "refuse")

res_pending = phonegate.ask(
    99, "Shut down PC", "power off",
    lambda: (ran_flag.__setitem__("count", ran_flag["count"] + 1) or "shutdown ok"),
    tool="remote_power", action="shutdown", times=2,
)
check("phonegate ask returns pending", "CONFIRMATION_PENDING" in res_pending and len(asked_msgs) == 1)
nonce = asked_msgs[0][2]
check("phonegate step 1 prompts step 2", "2/2" in phonegate.answer(99, nonce, 1, True) and ran_flag["count"] == 0)
phonegate.answer(99, nonce, 2, True)
time.sleep(0.25)
check("phonegate step 2 runs action", ran_flag["count"] == 1)

# Cancel path
asked_msgs.clear()
phonegate.ask(99, "Delete file", "x.txt", lambda: ran_flag.__setitem__("count", 999), tool="file_controller", action="delete", times=1)
cancel_res = phonegate.reply_to_waiting("no", chat=99)
check("phonegate natural reply 'no' cancels", cancel_res is not None and ran_flag["count"] == 1)
phonegate.unbind(fake_ask)

# ── remotelog ──────────────────────────────────────────────────────────────
remotelog.record("test_tool", "act", "ran")
recent = remotelog.recent(10)
check("remotelog recorded entry", any(r.get("tool") == "test_tool" and r.get("outcome") == "ran" for r in recent))
check("remotelog no content field", all("text" not in r and "args" not in r for r in recent))

# ── upnp & park & remotemode ───────────────────────────────────────────────
check("upnp cgnat true", upnp.is_cgnat("100.64.10.1") is True)
check("upnp cgnat false", upnp.is_cgnat("8.8.8.8") is False)
caps = park.capabilities()
check("park capabilities dict", isinstance(caps, dict) and "supported" in caps)
check("remotemode local_mac format", remotemode.local_mac() == "" or ":" in remotemode.local_mac())

# ── real telegram_remote plugin + LockBox routing (no network) ─────────────
from core import phone as _phone_mod
from plugins import telegram_remote as _tg_mod
check("tg plugin name", _tg_mod.PLUGIN.get("name") == "telegram_remote")
_tg_fields = (_tg_mod.PLUGIN_SETTINGS or {}).get("fields") or []
check("tg full PLUGIN_SETTINGS (>=10 fields)", len(_tg_fields) >= 10, str(len(_tg_fields)))
check("phone.api_address accepts loopback", _phone_mod.api_address("http://127.0.0.1:47123/") == "http://127.0.0.1:47123")
check("phone.api_address rejects plain external http", _phone_mod.api_address("http://evil.example") == "")
_orig_link = _phone_mod.link
try:
    _phone_mod.link = lambda: {"bot_token": "tok_local", "owner_id": 77, "api_base": "http://127.0.0.1:47199"}
    check("tg _base routes linked bot to LockBox", _tg_mod._base("tok_local") == "http://127.0.0.1:47199")
    merged_tg = _phone_mod.telegram_settings({})
    check("phone.telegram_settings merges owner", merged_tg.get("allowed_chat_ids") == "77" and merged_tg.get("bot_token") == "tok_local")
finally:
    _phone_mod.link = _orig_link

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
