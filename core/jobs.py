"""core/jobs.py — capability categories for Plugin Manager & First Steps."""
from __future__ import annotations

import threading

JOBS: dict[str, dict] = {
    "control": {
        "title": "Controls your computer",
        "what": "Apps, windows, settings, files and music: you say it, it's done.",
        "order": 1,
    },
    "day": {
        "title": "Runs your day",
        "what": "Routines, morning brief, reminders, email, calendar and phone access.",
        "order": 2,
    },
    "see": {
        "title": "Sees and understands",
        "what": "Your screen, camera, documents, videos, web and live visual panels.",
        "order": 3,
    },
    "more": {
        "title": "More",
        "what": "Smart home, 3D printing, coding, fitness and maker tools.",
        "order": 4,
    },
}

_PLUGIN_JOB_MAP: dict[str, str] = {
    "screen_agent": "control",
    "game_updater": "control",
    "gesture_control": "control",
    "disk_map": "control",
    "connected_apps": "control",
    "telegram_remote": "day",
    "cloud_agent": "day",
    "gmail_control": "day",
    "calendar_control": "day",
    "subscription_radar": "day",
    "paper_reminders": "day",
    "shopping_list": "day",
    "pomodoro": "day",
    "water_reminder": "day",
    "whatsapp_call": "day",
    "flight_finder": "day",
    "shop_assistant": "day",
    "maps": "day",
    "document_review": "see",
    "video_summarizer": "see",
    "live_subtitles": "see",
    "live_panels": "see",
    "show_visual": "see",
    "visual_panel": "see",
    "fridge_chef": "see",
    "calorie_counter": "see",
    "build_guide": "see",
    "posture_guard": "see",
    "planet_watch": "see",
    "face_lock": "control",
    "holo_desk": "see",
    "excel_writer": "control",
    "obsidian_vault": "day",
    "quiz": "see",
    "spaced_repetition": "day",
    "code_helper": "more",
    "coding_autopilot": "more",
    "home_assistant": "more",
    "smart_home": "more",
    "printer_control": "more",
    "pushup_counter": "more",
}

_lock = threading.Lock()
_extra: dict[str, str] = {}


def register(name: str, job: str) -> None:
    key = (name or "").strip()
    j = (job or "").strip().lower()
    if key and j in JOBS:
        with _lock:
            _extra[key] = j


def of(name: str, declared: str = "") -> str:
    d = (declared or "").strip().lower()
    if d in JOBS:
        return d
    with _lock:
        if name in _extra:
            return _extra[name]
    return _PLUGIN_JOB_MAP.get(name, "more")


def title(job: str) -> str:
    return JOBS.get(job, JOBS["more"])["title"]


def what(job: str) -> str:
    return JOBS.get(job, JOBS["more"])["what"]


def ordered_keys() -> list[str]:
    return sorted(JOBS.keys(), key=lambda k: JOBS[k]["order"])
