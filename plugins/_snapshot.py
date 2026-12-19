"""plugins/_snapshot.py — fast screen capture helper returning JPEG bytes + dimensions."""
from __future__ import annotations

import io


def capture_jpeg(monitor_index: int = 1, max_dim: int = 1600, quality: int = 75) -> tuple[bytes, int, int]:
    import mss
    from PIL import Image
    with mss.mss() as sct:
        mons = sct.monitors
        idx = monitor_index if 0 <= monitor_index < len(mons) else 1
        shot = sct.grab(mons[idx])
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
        w, h = img.size
        if max(w, h) > max_dim:
            img.thumbnail((max_dim, max_dim))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        return buf.getvalue(), w, h
