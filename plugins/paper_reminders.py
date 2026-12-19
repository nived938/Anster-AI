"""plugins/paper_reminders.py — read_paper tool: reads notes/bills from camera or file."""
from __future__ import annotations

from pathlib import Path

from core import gemini
from google.genai import types as gtypes


def _capture_camera() -> tuple[bytes | None, str]:
    try:
        import cv2
        from memory.config_manager import get_camera_index
        cap = cv2.VideoCapture(int(get_camera_index() or 0))
        try:
            ok, frame = cap.read()
            if not ok or frame is None:
                return None, "Could not capture a frame from the camera."
            ok_enc, buf = cv2.imencode(".jpg", frame)
            return (bytes(buf), "") if ok_enc else (None, "Could not encode camera frame.")
        finally:
            cap.release()
    except Exception as e:
        return None, f"Camera error: {e}"

PLUGIN = {
    "name": "read_paper",
    "default_enabled": False,
    "label": "Paper & Bill Reader",
    "summary": "Reads a printed bill, letter, or note from the camera or image file and extracts dates/reminders.",
    "description": "Read a paper, bill, receipt, or note via camera or file and extract key dates, amounts, and reminder suggestions.",
    "job": "day",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "source": {"type": "STRING", "enum": ["camera", "file"]},
            "path": {"type": "STRING"},
            "request": {"type": "STRING"},
        },
    },
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        src = str(p.get("source") or "camera").strip().lower()
        req = str(p.get("request") or "Extract title, key dates, amounts due, and suggested reminders.").strip()
        if src == "file":
            fp = Path(str(p.get("path") or (getattr(player, "current_file", "") if player else "") or ""))
            if not fp.is_file():
                return "Provide a valid image file path."
            data = fp.read_bytes()
            mime = "image/png" if fp.suffix.lower() == ".png" else "image/jpeg"
        else:
            data, err = _capture_camera()
            if not data:
                return err
            mime = "image/jpeg"
        parts = [gtypes.Part.from_bytes(data=data, mime_type=mime), req]
        ans = gemini.text(parts, tier=gemini.SMART)
        if player is not None and ans:
            player.show_content("PAPER READER", ans)
        return ans[:700] or "Could not read that paper."
    except Exception as e:
        return f"Paper reader error: {e}"
