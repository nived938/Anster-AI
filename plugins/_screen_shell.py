"""plugins/_screen_shell.py — optional guarded command execution helper for screen_agent."""
from __future__ import annotations

import subprocess
from core import confirm, phonegate


def run_guarded(command: str, timeout: int = 20) -> str:
    cmd = str(command or "").strip()
    if not cmd:
        return "Empty command."

    def _exec() -> str:
        try:
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
            out = (r.stdout or r.stderr or "").strip()
            return f"exit={r.returncode} {out[:500]}"
        except Exception as e:
            return f"failed: {e}"

    chat = phonegate.active()
    if chat is not None:
        return phonegate.ask(chat, f"Run command: {cmd[:60]}", cmd[:240], _exec, tool="screen_agent", action="run")
    return confirm.request("screen_agent_cmd", f"Run command: {cmd[:60]}", cmd[:240], _exec)
