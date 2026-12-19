"""plugins/fridge_chef.py — suggests 3 recipes from ingredients seen via camera, file, or text."""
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
    "name": "fridge_chef",
    "default_enabled": False,
    "label": "Fridge Chef",
    "summary": "Looks at your fridge or ingredient list and suggests 3 meals you can cook right now.",
    "description": "Suggest 3 dishes from ingredients seen on camera, from an image file, or listed in words.",
    "job": "see",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "source": {"type": "STRING", "enum": ["camera", "file", "text"]},
            "ingredients": {"type": "STRING"},
            "path": {"type": "STRING"},
            "wishes": {"type": "STRING"},
        },
    },
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        src = str(p.get("source") or "text").strip().lower()
        contents: list = []
        if src == "camera":
            jpg, err = _capture_camera()
            if not jpg:
                return err
            contents.append(gtypes.Part.from_bytes(data=jpg, mime_type="image/jpeg"))
        elif src == "file":
            fp = Path(str(p.get("path") or (getattr(player, "current_file", "") if player else "") or ""))
            if fp.is_file():
                contents.append(gtypes.Part.from_bytes(data=fp.read_bytes(), mime_type="image/jpeg"))
        ing = str(p.get("ingredients") or "").strip()
        wishes = str(p.get("wishes") or "").strip()
        contents.append(
            f"Suggest 3 practical dishes with steps.\nIngredients: {ing or '(see image)'}\nPreferences: {wishes or 'none'}"
        )
        ans = gemini.text(contents, tier=gemini.SMART)
        if player is not None and ans:
            player.show_content("FRIDGE CHEF", ans)
        return ans[:700] or "Could not generate recipe ideas right now."
    except Exception as e:
        return f"Fridge Chef error: {e}"
