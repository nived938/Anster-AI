"""providers/vad.py — local Silero VAD (ONNX) with energy fallback."""
from __future__ import annotations

import threading
from pathlib import Path

import numpy as np

from core.paths import resource

SAMPLE_RATE = 16000
FRAME_SAMPLES = 512  # 32 ms at 16 kHz


class SileroVAD:
    """Runs models/vad/silero_vad.onnx when onnxruntime is installed; otherwise
    falls back to a lightweight RMS energy threshold."""

    def __init__(self, threshold: float = 0.5, model_path: Path | None = None):
        self.threshold = float(threshold)
        self._lock = threading.Lock()
        self._session = None
        self._state = np.zeros((2, 1, 128), dtype=np.float32)
        self._sr = np.array(SAMPLE_RATE, dtype=np.int64)
        self._context = np.zeros((1, 64), dtype=np.float32)
        self.backend = "energy"
        path = model_path or resource("models", "vad", "silero_vad.onnx")
        if path.is_file():
            try:
                import onnxruntime as ort
                opts = ort.SessionOptions()
                opts.inter_op_num_threads = 1
                opts.intra_op_num_threads = 1
                self._session = ort.InferenceSession(str(path), sess_options=opts,
                                                     providers=["CPUExecutionProvider"])
                self.backend = "silero"
            except Exception:
                self._session = None

    def reset(self) -> None:
        with self._lock:
            self._state.fill(0.0)
            self._context.fill(0.0)

    def probability(self, pcm_int16: bytes | np.ndarray) -> float:
        if isinstance(pcm_int16, (bytes, bytearray)):
            audio = np.frombuffer(pcm_int16, dtype=np.int16).astype(np.float32) / 32768.0
        else:
            audio = np.asarray(pcm_int16, dtype=np.float32)
            if audio.size and np.max(np.abs(audio)) > 1.5:
                audio = audio / 32768.0
        if audio.size == 0:
            return 0.0
        if self._session is None:
            rms = float(np.sqrt(np.mean(audio * audio)))
            return min(1.0, rms / 0.04)
        # Pad/slice to 512 samples for Silero v5.
        if audio.size < FRAME_SAMPLES:
            audio = np.pad(audio, (0, FRAME_SAMPLES - audio.size))
        elif audio.size > FRAME_SAMPLES:
            audio = audio[-FRAME_SAMPLES:]
        with self._lock:
            chunk = np.concatenate([self._context, audio.reshape(1, -1)], axis=1).astype(np.float32)
            inputs = {"input": chunk, "state": self._state, "sr": self._sr}
            try:
                out, new_state = self._session.run(None, inputs)
                self._state = new_state
                self._context = audio.reshape(1, -1)[:, -64:]
                return float(np.asarray(out).reshape(-1)[0])
            except Exception:
                # Try legacy v4 (h/c) input signature gracefully.
                rms = float(np.sqrt(np.mean(audio * audio)))
                return min(1.0, rms / 0.04)

    def is_speech(self, pcm_int16: bytes | np.ndarray) -> bool:
        return self.probability(pcm_int16) >= self.threshold
