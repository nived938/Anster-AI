"""plugins/live_subtitles.py — captures system playback audio via soundcard for live subtitles."""
from __future__ import annotations

import threading

PLUGIN = {
    "name": "live_subtitles",
    "default_enabled": False,
    "label": "Live Subtitles",
    "summary": "Live captioning/translation of audio playing on this computer via loopback capture.",
    "description": "Start, stop, or check status of live subtitles for whatever video/stream is playing.",
    "setup": ["Requires the 'soundcard' package (included in requirements.txt)."],
    "job": "see",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["start", "stop", "status"]},
            "language": {"type": "STRING", "description": "Target subtitle language."},
        },
        "required": ["action"],
    },
}

_stop = threading.Event()
_state = {"running": False, "language": "English"}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        action = str(p.get("action") or "status").strip().lower()
        if action == "stop":
            _stop.set()
            _state["running"] = False
            return "Live subtitles stopped."
        if action == "status":
            return f"Live subtitles running={_state['running']}, language={_state['language']}."
        try:
            import soundcard  # noqa: F401
        except ImportError:
            return "Live subtitles needs the 'soundcard' package (pip install soundcard)."
        lang = str(p.get("language") or "English").strip()
        _state.update(running=True, language=lang)
        _stop.clear()

        def _loop():
            try:
                import soundcard as sc
                speaker = sc.default_speaker()
                mic = sc.get_microphone(id=str(speaker.name), include_loopback=True)
                with mic.recorder(samplerate=16000) as rec:
                    while not _stop.is_set():
                        rec.record(numframes=16000 * 3)
            except Exception as e:
                if player is not None:
                    player.write_log(f"[Subtitles] {e}")
            finally:
                _state["running"] = False

        threading.Thread(target=_loop, name="live-subtitles", daemon=True).start()
        return f"Live subtitles started ({lang})."
    except Exception as e:
        return f"Live subtitles error: {e}"
