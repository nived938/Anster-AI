"""Example JARVIS user plugin: reports how long this computer has been on."""
import time
import psutil

PLUGIN = {
    "name": "computer_uptime",
    "description": (
        "Tells how long this computer has been switched on since it last started "
        "(its uptime), and when it started."
    ),
    "parameters": {"type": "OBJECT", "properties": {}},
    "label": "Computer uptime",
    "summary": "Tells how long this computer has been on.",
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        booted = psutil.boot_time()
    except Exception as e:
        return f"result=failed reason={type(e).__name__}"
    minutes = int((time.time() - booted) // 60)
    started = time.strftime("%Y-%m-%d %H:%M", time.localtime(booted))
    return (
        f"result=done uptime_hours={minutes // 60} "
        f"uptime_minutes={minutes % 60} started={started!r}"
    )
