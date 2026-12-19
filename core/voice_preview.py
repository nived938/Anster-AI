"""core/voice_preview.py — non-blocking voice sample playback via sounddevice/PCM."""
from __future__ import annotations

import threading


def play_pcm(pcm: bytes, sample_rate: int = 24000, on_done=None) -> bool:
    if not pcm:
        return False

    def _run() -> None:
        try:
            import numpy as np
            import sounddevice as sd
            samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            sd.play(samples, samplerate=sample_rate, blocking=True)
        except Exception:
            pass
        finally:
            if callable(on_done):
                try:
                    on_done()
                except Exception:
                    pass

    threading.Thread(target=_run, name="voice-preview", daemon=True).start()
    return True
