"""Tests for the 5 extra actions + core utility modules.
Run: python -m core._actions_extra_tests
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from actions import action_history, assistant_help, call_me, world_time
from core import (
    followup, journal, missed_call, sitesearch, tool_args, tool_budget, user_error,
)

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


# journal + action_history
with tempfile.TemporaryDirectory() as td:
    orig = journal._path
    journal._path = lambda: Path(td) / "journal.json"
    try:
        journal.record("open_app", {"app": "Notepad", "api_key": "SECRET123"}, outcome="done")
        rows = journal.entries(query="notepad", since_s=3600)
        check("journal records & searches", len(rows) == 1 and "SECRET123" not in rows[0]["args"])
        ah = action_history.action_history({"action": "list", "query": "open_app"})
        check("action_history lists entries", "open_app" in ah)
        cleared = action_history.action_history({"action": "clear"})
        check("action_history clears entries", "removed" in cleared and journal.entries(since_s=3600) == [])
    finally:
        journal._path = orig

# world_time
wt_tokyo = world_time.world_time({"place": "Tokyo"})
check("world_time Tokyo", "Asia/Tokyo" in wt_tokyo and "UTC+09:00" in wt_tokyo, wt_tokyo)
wt_local = world_time.world_time({})
check("world_time local", "Local time" in wt_local, wt_local)

# assistant_help
ah_diag = assistant_help.assistant_help({"topic": "phone", "diagnose": True})
check("assistant_help manual + diagnose", "Phone" in ah_diag and "Live Diagnostics" in ah_diag)

# call_me (immediate with no phone channel falls back to desktop notification)
cm = call_me.call_me({"in_seconds": 0, "message": "Test ring"})
check("call_me returns string", isinstance(cm, str) and len(cm) > 5, cm)

# sitesearch
check("sitesearch youtube", sitesearch.search_url("YouTube", "python tutorial") == "https://www.youtube.com/results?search_query=python+tutorial")
check("sitesearch unknown returns None", sitesearch.search_url("nonexistentsite999", "x") is None)

# tool_args
normed = tool_args.normalize(
    {"Action": "LIST", "COUNT": "5", "FLAG": "yes"},
    {"properties": {"action": {"type": "STRING", "enum": ["list", "add"]}, "count": {"type": "INTEGER"}, "flag": {"type": "BOOLEAN"}}},
)
check("tool_args coerces & matches enum", normed == {"action": "list", "count": 5, "flag": True}, str(normed))

# tool_budget
decls = [{"name": f"t{i}", "description": "desc " * 20, "tier": "core" if i < 2 else "extra"} for i in range(10)]
inline, deferred = tool_budget.split(decls, max_inline=4)
check("tool_budget splits cleanly", len(inline) == 4 and len(deferred) == 6 and inline[0]["name"] == "t0")

# followup
followup.register("job1", "call me", approved=True)
check("followup peek/pop", followup.peek("job1") is not None and followup.pop("job1")["approved"] is True and followup.pop("job1") is None)

# missed_call
check("missed_call detects false refusal", missed_call.refused_tool("I can't check the weather.", {"weather_report"}) == "weather_report")
check("missed_call flags unsourced numbers", missed_call.has_unsourced_figures("The price is 9999 USD.", ["No figures here."]) is True)

# user_error
check("user_error scrubs key", "[KEY]" in user_error.scrub("bad AIzaSyFakeKey12345678901234567890"))
check("user_error plain HTTP 429", "Too many requests" in user_error.plain("HTTP 429 rate limited"))

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
