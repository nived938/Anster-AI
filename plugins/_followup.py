"""plugins/_followup.py — post-job follow-up helper (notify, call, or run action)."""
from __future__ import annotations

from core import followup, notify, reach


def schedule(job_id: str, instruction: str = "", call_on_done: bool = False) -> None:
    if call_on_done:
        followup.register(job_id, instruction or "call_on_done", approved=True)
    elif instruction:
        followup.register(job_id, instruction, approved=False)


def complete(job_id: str, summary: str, call_on_done: bool = False, player=None) -> str:
    pending = followup.pop(job_id)
    if call_on_done or (pending and pending.get("instruction") == "call_on_done"):
        if not reach.ring("JARVIS — Job done", summary):
            notify.send("JARVIS — Job done", summary)
    else:
        reach.tell(f"Job done: {summary}")
        notify.send("JARVIS — Job done", summary)
    if player is not None:
        try:
            player.write_log(f"JOB DONE: {summary}")
        except Exception:
            pass
    return summary
