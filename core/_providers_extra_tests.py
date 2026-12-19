"""Tests for providers/vad.py (Silero ONNX), _voice_cache.py, _speakable.py, _numbers.py, and registry.
Run: python -m core._providers_extra_tests
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from providers import _numbers, _speakable, _voice_cache, registry, vad

PASS = FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


detector = vad.SileroVAD()
check("Silero VAD loads ONNX", detector.backend == "silero", detector.backend)
silence = np.zeros(512, dtype=np.int16)
p_sil = detector.probability(silence)
check("Silero VAD silence prob low", 0.0 <= p_sil < 0.5, str(p_sil))

with tempfile.TemporaryDirectory() as td:
    folder = Path(td)
    check("voice_cache put/get", _voice_cache.put("hello", "Charon", b"\x00\x01" * 100, folder=folder) is True)
    check("voice_cache hit", _voice_cache.get("hello", "Charon", folder=folder) == b"\x00\x01" * 100)
    check("voice_cache miss", _voice_cache.get("other", "Charon", folder=folder) is None)
    _voice_cache.put("a", "v", b"\x01" * 600, folder=folder, max_bytes=800)
    _voice_cache.put("b", "v", b"\x02" * 600, folder=folder, max_bytes=800)
    left = list(folder.glob("*.pcm"))
    check("voice_cache LRU evicts", len(left) <= 1, str(len(left)))

sp = _speakable.speakable("## Title\n- Visit https://example.com on 2026-12-19 at 09:05\n**Bold** `code`")
check("speakable strips md/urls/dates", "https://" not in sp and "December 19, 2026" in sp and "##" not in sp, sp)
check("numbers spells time", "9 oh 5" in _numbers.normalize_numbers("at 09:05"))

llms = {d["id"] for d in registry.discover("llm")}
stts = {d["id"] for d in registry.discover("stt")}
ttss = {d["id"] for d in registry.discover("tts")}
check("registry includes gemini_rest", "gemini_rest" in llms)
check("registry includes gemini_stt", "gemini_stt" in stts)
check("registry includes gemini_tts & openai_tts", {"gemini_tts", "openai_tts"}.issubset(ttss))

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
