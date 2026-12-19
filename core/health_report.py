"""core/health_report.py — live diagnostic check used by assistant_help(diagnose=True)."""
from __future__ import annotations

import platform
from core import logfile
from memory.config_manager import (
    get_gemini_key, get_phone_link, get_provider_mode, get_remote_mode, get_wake_word_enabled,
)


def _line(label: str, fn) -> str:
    try:
        return f"- {label}: {fn()}"
    except Exception as e:
        return f"- {label}: could not be read ({type(e).__name__})"


def _phone() -> str:
    link = get_phone_link()
    rm = get_remote_mode()
    if not link:
        return "no phone paired"
    kind = link.get("kind") or ("app" if str(link.get("api_base", "")).startswith("http://127.0.0.1") else "telegram")
    master = "ON" if rm.get("master") else "OFF"
    cmds = "ON" if rm.get("accept_commands") else "OFF"
    return f"paired ({kind}); master={master}, commands={cmds}, screen={'ON' if rm.get('allow_screen') else 'OFF'}"


def _plugins() -> str:
    from memory.config_manager import load_api_keys
    pe = load_api_keys().get("plugins_enabled") or {}
    on = sorted(k for k, v in pe.items() if v is True)
    off = sorted(k for k, v in pe.items() if v is False)
    return f"{len(on)} explicitly ON ({', '.join(on[:10]) or 'none'}), {len(off)} explicitly OFF"


def _errors() -> str:
    t = logfile.tail(40)
    bad = [ln for ln in t.splitlines() if "ERROR" in ln or "FAIL" in ln or "Exception" in ln]
    return f"{len(bad)} recent error line(s)" if bad else "no recent errors"


def _models() -> str:
    from core.paths import resource
    vad = resource("models", "vad", "silero_vad.onnx").is_file()
    face = resource("models", "face", "face_detection_yunet_2023mar.onnx").is_file()
    hands = resource("models", "hands", "palm_detection_mediapipe_2023feb.onnx").is_file()
    return f"vad={'ok' if vad else 'missing'}, face={'ok' if face else 'missing'}, hands={'ok' if hands else 'missing'}"


def report() -> str:
    lines = [
        "## Live Diagnostics",
        _line("OS", lambda: f"{platform.system()} {platform.release()}"),
        _line("Engine", lambda: f"{get_provider_mode()}; gemini_key={'set' if get_gemini_key() else 'missing'}"),
        _line("Wake word", lambda: "ON" if get_wake_word_enabled() else "OFF"),
        _line("Phone", _phone),
        _line("Remote Mode", lambda: get_remote_mode().get("mode", "off")),
        _line("Models", _models),
        _line("Plugins", _plugins),
        _line("Logs", _errors),
    ]
    return "\n".join(lines)
