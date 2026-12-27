"""plugins/ai_photo_studio.py — Webcam photo, AI image generation & HUD editing.

Supports the full voice/text workflow directly inside the JARVIS HUD:
  * "take a picture of me and put in the hud ui"      -> action='capture_hud'
  * "take a picture of me and make it as an ai image" -> action='capture_and_ai'
  * "change the background to christmas theme and add a hat to my head"
                                                       -> action='edit_current'
  * "generate an image of ..."                         -> action='generate'
  * "undo" / "show all my photos"                      -> action='undo' / 'show_history'

Model fallback ladder (mirrors core/gemini.py):
  * Auto-discovers live Gemini image models via `client.models.list()` and tries
    them in priority order, cooling down 429 (quota) and 404 (gone) models.
  * Falls back to a configured Cloudflare Workers AI endpoint (compatible with
    saurav-z/free-image-generation-api `worker.js`: POST JSON {"prompt": ...}
    with `Authorization: Bearer <API_KEY>`).

Plugin Settings (Settings -> Plugin Settings -> AI PHOTO STUDIO):
  * Provider order (auto | gemini | cloudflare)
  * Cloudflare Workers URL & Bearer API key (masked with SHOW/HIDE)
  * Optional Gemini image model override & auto-discovery toggle
  * Default AI style, save folder (BROWSE button), before/after gallery toggle

Follows Mark 60/AGENTS.md: zero Qt imports, run() never raises, player=None safe.
"""
from __future__ import annotations

import base64
import io
import json
import threading
import time
from pathlib import Path
from typing import Any

from core import outcome

_NS = "ai_photo_studio"

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "📸  AI PHOTO STUDIO",
    "note": (
        "Uses available Gemini image models with automatic fallback, plus an "
        "optional Cloudflare Workers AI endpoint (saurav-z/free-image-generation-api)."
    ),
    "fields": [
        {
            "key": "provider",
            "label": "Image Provider Order",
            "type": "choice",
            "options": ["auto", "gemini", "cloudflare"],
            "default": "auto",
        },
        {
            "key": "cloudflare_url",
            "label": "Cloudflare Workers URL",
            "type": "text",
            "placeholder": "https://your-worker.your-subdomain.workers.dev/",
        },
        {
            "key": "cloudflare_api_key",
            "label": "Cloudflare Workers API Key (Bearer token)",
            "type": "password",
            "secret": True,
            "placeholder": "Paste Worker API_KEY",
        },
        {
            "key": "gemini_image_model",
            "label": "Preferred Gemini Image Model (blank = auto)",
            "type": "text",
            "placeholder": "gemini-3.1-flash-image",
        },
        {
            "key": "auto_discover_models",
            "label": "Auto-discover & fallback across Gemini image models",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "default_style",
            "label": "Default style when turning webcam photo into AI image",
            "type": "text",
            "default": "natural candid handheld photograph, real daylight, unedited skin and textures, authentic environment, no CGI look",
        },
        {
            "key": "save_folder",
            "label": "Folder to save captured & generated images",
            "type": "text",
            "folder": True,
            "placeholder": "Default: ai_photos/",
        },
        {
            "key": "show_before_after",
            "label": "Show original & AI image side by side in HUD gallery",
            "type": "toggle",
            "default": False,
        },
        {
            "key": "cf_model",
            "label": "Cloudflare Workers AI model",
            "type": "choice",
            "options": [
                "auto",
                "@cf/black-forest-labs/flux-2-dev",
                "@cf/black-forest-labs/flux-2-klein-9b",
                "@cf/leonardo/phoenix-1.0",
                "@cf/leonardo/lucid-origin",
                "@cf/black-forest-labs/flux-1-schnell",
            ],
            "default": "@cf/black-forest-labs/flux-2-dev",
        },
        {
            "key": "cf_steps",
            "label": "Cloudflare FLUX.2 quality steps (25-30 = best natural photo)",
            "type": "choice",
            "options": ["4", "8", "15", "20", "25", "30"],
            "default": "30",
        },
        {
            "key": "enhance_prompts",
            "label": "Rewrite short/edit requests into crisp FLUX prompts",
            "type": "toggle",
            "default": True,
        },
        {
            "key": "timeout_seconds",
            "label": "Request timeout (seconds)",
            "type": "choice",
            "options": ["25", "45", "60", "90"],
            "default": "45",
        },
    ],
}

# Preferred Gemini image model order (newly discovered live models are appended automatically).
_DEFAULT_IMAGE_LADDER = (
    "gemini-3.1-flash-image",
    "gemini-3.1-flash-image-preview",
    "gemini-3.1-flash-lite-image",
    "gemini-2.5-flash-image",
    "gemini-3-pro-image",
    "gemini-3-pro-image-preview",
    "gemini-nano-banana-3",
    "gemini-nano-banana-2.1",
    "nano-banana-pro-preview",
)

_IMAGE_KEYWORDS = ("image", "imagen", "banana", "photo", "paint", "draw")
_COOLDOWN_QUOTA_S = 10 * 60
_COOLDOWN_GONE_S = 6 * 60 * 60
_DISCOVER_TTL_S = 15 * 60

_lock = threading.Lock()
_cooldown: dict[str, float] = {}
_discovered_cache: tuple[float, list[str]] = (0.0, [])
_state: dict[str, Any] = {
    "current_path": "",
    "current_title": "",
    "history": [],  # list[dict]: {"path", "title", "origin", "prompt"}
    "job_gen": 0,   # incremented on each new image generation/edit job
}


def _loading_show(player, title: str, prompt: str, stage: str) -> None:
    if player is not None and hasattr(player, "show_image_loading"):
        try:
            player.show_image_loading(title=title, prompt=prompt, stage=stage)
        except Exception:
            pass


def _loading_hide(player) -> None:
    if player is not None and hasattr(player, "hide_image_loading"):
        try:
            player.hide_image_loading()
        except Exception:
            pass


def _say(player, instruction: str) -> None:
    if player is not None and hasattr(player, "request_say"):
        try:
            player.request_say(instruction)
        except Exception:
            pass


def _is_live_async(player, params: dict) -> bool:
    """Use background thread + immediate speech on live GUI (sync in unit/headless tests)."""
    if params.get("sync") is True:
        return False
    return player is not None and hasattr(player, "show_image_loading") and hasattr(player, "request_say")


# ─────────────────────────────────────────────────────────────────────────────
#  Settings & paths
# ─────────────────────────────────────────────────────────────────────────────
def _setting(key: str, default: Any = "") -> Any:
    try:
        from memory.config_manager import get_plugin_setting
        val = get_plugin_setting(_NS, key, default)
    except Exception:
        return default
    return default if val in (None, "") else val


def _save_dir() -> Path:
    raw = str(_setting("save_folder", "") or "").strip()
    if raw:
        try:
            d = Path(raw).expanduser()
            d.mkdir(parents=True, exist_ok=True)
            return d
        except Exception:
            pass
    try:
        from core.paths import data_dir
        d = data_dir() / "ai_photos"
    except Exception:
        d = Path(__file__).resolve().parent.parent / "ai_photos"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _timeout_s() -> int:
    try:
        return max(10, min(120, int(str(_setting("timeout_seconds", "45")))))
    except Exception:
        return 45


def _ext_for_mime(mime: str) -> str:
    m = (mime or "").lower()
    if "png" in m:
        return ".png"
    if "webp" in m:
        return ".webp"
    if "gif" in m:
        return ".gif"
    return ".jpg"


def _save_bytes(data: bytes, prefix: str, mime: str = "image/png") -> Path:
    out = _save_dir() / f"{prefix}_{time.strftime('%Y%m%d_%H%M%S')}_{int(time.time() * 1000) % 1000:03d}{_ext_for_mime(mime)}"
    out.write_bytes(data)
    return out


# ─────────────────────────────────────────────────────────────────────────────
#  HUD presentation & history
# ─────────────────────────────────────────────────────────────────────────────
def _log(player, text: str) -> None:
    if player is not None and hasattr(player, "write_log"):
        try:
            player.write_log(text)
        except Exception:
            pass


def _remember(path: str, title: str, origin: str = "DISK", prompt: str = "") -> None:
    with _lock:
        _state["current_path"] = path
        _state["current_title"] = title
        hist: list[dict[str, str]] = _state["history"]
        hist.append({"path": path, "title": title[:64], "origin": origin, "prompt": prompt[:200]})
        if len(hist) > 24:
            del hist[:-24]


def _show_on_hud(player, path: str, title: str, *, before_path: str = "", before_title: str = "") -> None:
    if player is None:
        return
    show_ba = bool(_setting("show_before_after", False))
    if show_ba and before_path and Path(before_path).exists() and hasattr(player, "show_images"):
        try:
            player.show_images(
                [
                    {"source": before_path, "local_path": before_path, "title": before_title or "BEFORE", "origin": "DISK"},
                    {"source": path, "local_path": path, "title": title or "AFTER", "origin": "DISK"},
                ],
                title=title[:44] or "AI PHOTO STUDIO",
            )
            return
        except Exception:
            pass
    if hasattr(player, "show_image"):
        try:
            player.show_image(path, title[:48])
            return
        except Exception:
            pass
    if hasattr(player, "show_images"):
        try:
            player.show_images(
                [{"source": path, "local_path": path, "title": title[:48], "origin": "DISK"}],
                title=title[:44] or "AI PHOTO STUDIO",
                selected=0,
            )
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────────────────────
#  Webcam capture
# ─────────────────────────────────────────────────────────────────────────────
def _capture_webcam_photo(player=None) -> tuple[Path | None, str]:
    """Capture a fresh frame from the webcam and save it as JPEG."""
    try:
        import cv2
    except Exception as exc:
        return None, f"OpenCV (cv2) is not installed: {exc}"

    try:
        from actions import screen_processor
        cam_idx = screen_processor._get_camera_index()
        backend = screen_processor._cv2_backend()
    except Exception:
        cam_idx = 0
        backend = 0

    cap = cv2.VideoCapture(cam_idx, backend)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None, f"could not open webcam (index {cam_idx})"

    frame = None
    try:
        # Warm up auto-exposure
        for _ in range(8):
            ok, f = cap.read()
            if ok and f is not None:
                frame = f
            time.sleep(0.04)
        ok, f = cap.read()
        if ok and f is not None:
            frame = f
    finally:
        cap.release()

    if frame is None:
        return None, "webcam returned no image frame"

    ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not ok:
        return None, "failed to encode webcam photo"

    out = _save_bytes(buf.tobytes(), "webcam", "image/jpeg")
    _log(player, f"Photo captured: {out.name}")
    return out, ""


# ─────────────────────────────────────────────────────────────────────────────
#  Gemini image model discovery & fallback ladder
# ─────────────────────────────────────────────────────────────────────────────
def _cooling(model: str) -> bool:
    with _lock:
        until = _cooldown.get(model, 0.0)
        if until and time.monotonic() < until:
            return True
        _cooldown.pop(model, None)
        return False


def _cool(model: str, err: str) -> None:
    low = (err or "").lower()
    if "429" in low or "quota" in low or "resource_exhausted" in low or "rate" in low:
        dur = _COOLDOWN_QUOTA_S
    elif "404" in low or "not found" in low or "no longer available" in low or "unsupported" in low:
        dur = _COOLDOWN_GONE_S
    else:
        return
    with _lock:
        _cooldown[model] = time.monotonic() + dur


def _is_image_model_name(name: str) -> bool:
    low = (name or "").lower()
    return any(tok in low for tok in _IMAGE_KEYWORDS)


def _discover_gemini_image_models(client=None, force: bool = False) -> list[str]:
    """Return ordered list of Gemini image models available to this API key."""
    global _discovered_cache
    pref = str(_setting("gemini_image_model", "") or "").strip().removeprefix("models/")
    auto = bool(_setting("auto_discover_models", True))

    live: list[str] = []
    if auto:
        now = time.monotonic()
        with _lock:
            ts, cached = _discovered_cache
        if cached and not force and (now - ts) < _DISCOVER_TTL_S:
            live = list(cached)
        else:
            try:
                if client is None:
                    from core import gemini
                    client = gemini.client(timeout_ms=15_000)
                found: list[str] = []
                for m in client.models.list():
                    nm = str(getattr(m, "name", "") or "").removeprefix("models/")
                    if not _is_image_model_name(nm):
                        continue
                    acts = list(getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", None) or [])
                    if acts and "generateContent" not in acts:
                        continue
                    found.append(nm)
                live = found
                with _lock:
                    _discovered_cache = (now, list(found))
            except Exception:
                live = list(_DEFAULT_IMAGE_LADDER)
    else:
        live = list(_DEFAULT_IMAGE_LADDER)

    ordered: list[str] = []
    seen: set[str] = set()

    def _add(m: str) -> None:
        m = (m or "").strip().removeprefix("models/")
        if m and m not in seen:
            seen.add(m)
            ordered.append(m)

    if pref:
        _add(pref)
    for m in _DEFAULT_IMAGE_LADDER:
        if not live or m in live:
            _add(m)
    for m in live:
        _add(m)
    return ordered


def _extract_image_part(resp) -> tuple[bytes | None, str]:
    for cand in getattr(resp, "candidates", None) or []:
        content = getattr(cand, "content", None)
        for part in getattr(content, "parts", None) or []:
            inl = getattr(part, "inline_data", None)
            if inl is not None and getattr(inl, "data", None):
                data = inl.data
                if isinstance(data, str):
                    try:
                        data = base64.b64decode(data)
                    except Exception:
                        continue
                mime = str(getattr(inl, "mime_type", "") or "image/png")
                return bytes(data), mime
    return None, ""


def _call_gemini_image(prompt: str, source_path: str = "", *, player=None, loading_title: str = "", raw_prompt: str = "") -> tuple[bytes | None, str, str, list[str]]:
    """Try available Gemini image models in order.

    Returns (image_bytes, mime, model_used, errors).
    """
    from google.genai import types as gtypes
    from core import gemini

    key = gemini.api_key()
    if not key:
        return None, "", "", ["no Gemini API key configured"]

    timeout_ms = _timeout_s() * 1000
    client = gemini.client(timeout_ms=timeout_ms, key=key)
    models = _discover_gemini_image_models(client=client)
    if not models:
        return None, "", "", ["no Gemini image models available"]

    contents: list[Any] = [prompt]
    if source_path and Path(source_path).exists():
        sp = Path(source_path)
        raw = sp.read_bytes()
        suffix = sp.suffix.lower()
        mime_in = {
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
        }.get(suffix, "image/jpeg")
        contents.append(gtypes.Part.from_bytes(data=raw, mime_type=mime_in))

    errors: list[str] = []
    skipped_cooling = 0
    for model in models:
        if _cooling(model):
            skipped_cooling += 1
            continue
        if loading_title:
            _loading_show(player, loading_title, raw_prompt or prompt, f"Trying Gemini ({model})…")
        try:
            resp = client.models.generate_content(
                model=model,
                contents=contents,
                config=gtypes.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
            )
            data, mime = _extract_image_part(resp)
            if data and len(data) > 128:
                return data, mime, model, errors
            errors.append(f"{model}: returned no image")
        except Exception as exc:
            msg = str(exc)
            _cool(model, msg)
            errors.append(f"{model}: {msg[:120]}")
            # Auth error stops immediately; quota/404/server errors advance to next model
            low = msg.lower()
            if "api_key_invalid" in low or "permission_denied" in low or "401" in low or "403" in low:
                break
            _log(player, f"Gemini image model {model} unavailable, trying next...")

    if skipped_cooling and not errors:
        errors.append(f"all {skipped_cooling} Gemini image model(s) are temporarily cooling down after quota/availability errors")
    return None, "", "", errors


# ─────────────────────────────────────────────────────────────────────────────
#  Cloudflare Workers AI client (saurav-z/free-image-generation-api compatible)
# ─────────────────────────────────────────────────────────────────────────────
def _cloudflare_configured() -> tuple[str, str]:
    url = str(_setting("cloudflare_url", "") or "").strip()
    key = str(_setting("cloudflare_api_key", "") or "").strip()
    return url, key


def _cf_steps() -> int:
    try:
        return max(1, min(30, int(str(_setting("cf_steps", "30")))))
    except Exception:
        return 30


def _cf_model() -> str:
    m = str(_setting("cf_model", "@cf/black-forest-labs/flux-2-dev") or "@cf/black-forest-labs/flux-2-dev").strip()
    return m or "@cf/black-forest-labs/flux-2-dev"


def _encode_ref_image_b64(source_path: str, max_edge: int = 768) -> str:
    """Resize and JPEG-encode a reference image as base64 for FLUX.2 image-to-image."""
    if not source_path or not Path(source_path).exists():
        return ""
    try:
        from PIL import Image
        img = Image.open(source_path).convert("RGB")
        long_edge = max(img.width, img.height)
        if long_edge > max_edge:
            scale = float(max_edge) / long_edge
            img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        return base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        try:
            return base64.b64encode(Path(source_path).read_bytes()).decode("ascii")
        except Exception:
            return ""


def _call_cloudflare(prompt: str, source_path: str = "") -> tuple[bytes | None, str, str, bool]:
    """Call Cloudflare Workers AI endpoint.

    Supports:
      * Upgraded FLUX.2 [dev] worker with real image-to-image (`image_b64`, `model`, `steps`)
      * Standard saurav-z/free-image-generation-api `worker.js` (`POST {"prompt": ...}`)
      * Raw `image/*` bytes OR JSON `{"image": "<base64>"}`

    Returns (image_bytes, mime, error, used_reference_edit).
    """
    url, key = _cloudflare_configured()
    if not url:
        return None, "", "Cloudflare Workers URL is not configured in Plugin Settings", False
    if not key:
        return None, "", "Cloudflare Workers API key is not configured in Plugin Settings", False

    try:
        import requests
    except Exception as exc:
        return None, "", f"requests unavailable: {exc}", False

    payload: dict[str, Any] = {
        "prompt": prompt,
        "steps": _cf_steps(),
    }
    chosen_model = _cf_model()
    if chosen_model and chosen_model != "auto":
        payload["model"] = chosen_model
    if source_path and Path(source_path).exists():
        b64_ref = _encode_ref_image_b64(source_path)
        if b64_ref:
            payload["image"] = b64_ref
            payload["image_mime"] = "image/jpeg"

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=max(_timeout_s(), 60 if source_path else _timeout_s()))
    except Exception as exc:
        return None, "", f"Cloudflare request failed: {exc}", False

    ctype = (r.headers.get("Content-Type") or "").lower()
    used_ref = (r.headers.get("X-Image-Edit") or "").lower() in ("true", "1", "yes")
    if r.status_code != 200:
        detail = r.text[:260]
        if "5028" in detail or "deprecated" in detail.lower():
            return (
                None,
                "",
                f"Cloudflare Worker HTTP {r.status_code}: worker model is deprecated ({detail}). "
                "Update worker.js model to '@cf/black-forest-labs/flux-2-dev' or '@cf/black-forest-labs/flux-1-schnell'.",
                False,
            )
        return None, "", f"Cloudflare Worker HTTP {r.status_code}: {detail}", False

    if ctype.startswith("image/"):
        if r.content.strip() == b"[object Object]":
            return (
                None,
                "",
                "Cloudflare Worker returned '[object Object]' — flux-1-schnell returns "
                "{ image: base64 } instead of raw bytes. Update worker.js to return "
                "json({ image: result.image }) or decode base64 to Uint8Array.",
                False,
            )
        if len(r.content) < 128:
            return None, "", f"Cloudflare Worker returned an empty image ({len(r.content)} bytes)", False
        return bytes(r.content), ctype.split(";", 1)[0].strip(), "", used_ref

    # Handle JSON base64 variants
    try:
        body = r.json()
        b64 = ""
        if isinstance(body, dict):
            b64 = str(body.get("image") or (body.get("result") or {}).get("image") or "")
            if body.get("edited") is True:
                used_ref = True
        if b64:
            if "," in b64 and b64.startswith("data:"):
                b64 = b64.split(",", 1)[1]
            return base64.b64decode(b64), "image/png", "", used_ref
    except Exception:
        pass

    # Fallback: sniff JPEG/PNG magic bytes
    raw = bytes(r.content)
    if raw.startswith(b"\xff\xd8\xff"):
        return raw, "image/jpeg", "", used_ref
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return raw, "image/png", "", used_ref
    return None, "", f"Cloudflare Worker returned unexpected content-type ({ctype or 'unknown'})", False


def _build_flux_prompt(user_prompt: str, source_path: str = "") -> str:
    """Turn a user request (and optional source photo) into one crisp FLUX prompt.

    Never passes Gemini edit-instruction wrappers ("Edit this exact image...")
    to text-to-image FLUX models, which confuse them and produce wrong scenes.
    """
    raw_q = (user_prompt or "").strip()
    if not bool(_setting("enhance_prompts", True)):
        return raw_q

    try:
        from core import gemini
        if source_path and Path(source_path).exists():
            from google.genai import types as gtypes
            raw_img = Path(source_path).read_bytes()
            suffix = Path(source_path).suffix.lower()
            mime_in = {".png": "image/png", ".webp": "image/webp"}.get(suffix, "image/jpeg")
            instr = (
                "Write ONE concise natural-photo prompt (max 75 words) depicting the EXACT person "
                "in this photo (visible age, skin tone, hair, beard/glasses if any, expression, pose, "
                f"clothing) WITH this change applied naturally: '{raw_q}'. "
                "Make it look like an authentic, unedited everyday handheld camera/smartphone photo: "
                "real skin texture, slight natural imperfections, believable lighting matching the "
                "environment, natural depth of field, zero studio/CGI sheen. "
                "FORBIDDEN words: hyperrealistic, ultra-detailed, glossy, 8k, cinematic, render, "
                "flawless, smooth, spotless, clean studio. "
                "Describe only the final scene visually — output ONLY the prompt text."
            )
            resp = gemini.call(
                [gtypes.Part.from_bytes(data=raw_img, mime_type=mime_in), instr],
                tier=gemini.FAST,
                timeout_ms=15_000,
            )
            out = str(getattr(resp, "text", "") or "").strip().strip('"').strip("'")
            if len(out) >= 15:
                return out[:560]
        else:
            instr = (
                "Rewrite this image request into ONE authentic, natural, everyday handheld photo "
                "prompt (max 85 words) so it looks like a real unedited photograph taken on a "
                "smartphone or 35mm camera — NOT AI art or 3D CGI. Keep EVERY object, color and "
                "brand the user asked for accurately. "
                "If it names a specific real-world car, gadget, or product (e.g. Tata Punch, "
                "Mahindra Thar), describe its real proportions, headlights/DRLs, grille, cladding "
                "and stance. "
                "Include REAL-WORLD texture & imperfection: weathered or slightly dusty road/curb, "
                "natural uneven daylight or dappled tree shade, everyday background details (trees, "
                "distant cars, ordinary buildings, natural shadows, subtle reflections, slight film/sensor grain). "
                "FORBIDDEN words: hyperrealistic, ultra-detailed, high-detail, glossy, 8k, cinematic, "
                "render, flawless, smooth, spotless, clean pavement, studio lighting, crisp. "
                f"Request: '{raw_q}'. Output ONLY the prompt text."
            )
            out = str(gemini.text(instr, tier=gemini.FAST) or "").strip().strip('"').strip("'")
            if len(out) >= 12:
                return out[:600]
    except Exception:
        pass
    return raw_q


def _generate_or_edit(
    prompt: str,
    source_path: str = "",
    *,
    raw_prompt: str = "",
    player=None,
    loading_title: str = "GENERATING IMAGE",
) -> tuple[bytes | None, str, str, bool, str]:
    """Run provider fallback ladder.

    Returns (img_bytes, mime, provider_label, was_direct_edit, error_summary).
    """
    provider = str(_setting("provider", "auto") or "auto").strip().lower()
    cf_url, cf_key = _cloudflare_configured()
    has_cf = bool(cf_url and cf_key)
    errs: list[str] = []
    clean_req = (raw_prompt or prompt or "").strip()

    def _try_gemini() -> tuple[bytes | None, str, str]:
        _loading_show(player, loading_title, clean_req, "Checking Gemini image models…")
        data, mime, model, g_errs = _call_gemini_image(
            prompt, source_path=source_path, player=player,
            loading_title=loading_title, raw_prompt=clean_req,
        )
        errs.extend(g_errs)
        return data, mime, (f"gemini:{model}" if model else "")

    def _try_cf() -> tuple[bytes | None, str, str, bool]:
        if not has_cf:
            return None, "", "", False
        _log(player, "Trying Cloudflare Workers fallback...")
        _loading_show(player, loading_title, clean_req, "Preparing natural prompt…")
        cf_prompt = (
            f"Keep the exact person, face, pose, and clothing from the reference photo; {clean_req}"
            if source_path and _cf_model() == "@cf/black-forest-labs/flux-2-dev"
            else _build_flux_prompt(clean_req, source_path=source_path)
        )
        _log(player, f"CF prompt: {cf_prompt[:110]}")
        cf_m = _cf_model().split("/")[-1]
        _loading_show(player, loading_title, clean_req, f"Rendering on Cloudflare {cf_m} ({_cf_steps()} steps)…")
        data, mime, cf_err, used_ref = _call_cloudflare(cf_prompt, source_path=source_path)
        if cf_err:
            _log(player, f"Cloudflare Workers failed: {cf_err[:160]}")
            errs.append(cf_err)
        lbl = "cloudflare-flux2-edit" if used_ref else "cloudflare-workers"
        return data, mime, (lbl if data else ""), used_ref

    # For edits on an existing image, always prefer Gemini first (true image-to-image!)
    if source_path:
        order = ("gemini", "cloudflare")
    elif provider == "cloudflare":
        order = ("cloudflare", "gemini")
    elif provider == "gemini":
        order = ("gemini", "cloudflare")
    else:
        order = ("gemini", "cloudflare")

    for rung in order:
        if rung == "gemini":
            data, mime, label = _try_gemini()
            if data:
                return data, mime, label, bool(source_path), ""
        elif rung == "cloudflare" and has_cf:
            data, mime, label, used_ref = _try_cf()
            if data:
                return data, mime, label, used_ref, ""

    # Always keep the Cloudflare error visible (previously hidden by errs[:4])
    cf_errs = [e for e in errs if "cloudflare" in e.lower()]
    gem_errs = [e for e in errs if "cloudflare" not in e.lower()]
    summary = gem_errs[:2] + cf_errs[:1]
    if not summary:
        summary = errs[:3]
    return None, "", "", False, " | ".join(summary) or "no image provider succeeded"


# ─────────────────────────────────────────────────────────────────────────────
#  Plugin Entry Point
# ─────────────────────────────────────────────────────────────────────────────
def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "").strip().lower()

        if not action:
            if params.get("prompt"):
                with _lock:
                    has_cur = bool(_state["current_path"])
                action = "edit_current" if has_cur else "generate"
            else:
                action = "capture_hud"

        if action in ("capture_hud", "capture", "photo", "take_photo", "selfie"):
            path, err = _capture_webcam_photo(player=player)
            if err or path is None:
                return outcome.failed("ai_photo_studio", err or "webcam capture failed")
            title = str(params.get("title") or "WEBCAM PHOTO")
            _remember(str(path), title, origin="DISK")
            _show_on_hud(player, str(path), title)
            return outcome.done(
                "ai_photo_studio",
                action="capture_hud",
                path=str(path),
                shown_in_hud=True,
                ready_for_edit=True,
            )

        if action in ("capture_and_ai", "ai_selfie", "stylize_me", "photo_to_ai"):
            src_path, err = _capture_webcam_photo(player=player)
            if err or src_path is None:
                return outcome.failed("ai_photo_studio", err or "webcam capture failed")
            _remember(str(src_path), "WEBCAM PHOTO", origin="DISK")

            user_prompt = str(params.get("prompt") or "").strip()
            style = str(_setting("default_style", "") or "").strip()
            prompt = user_prompt or f"Turn this webcam photo of the person into a {style}."
            _log(player, "Creating AI image from your photo...")

            def _do_capture_ai(my_gen: int, is_async: bool) -> str:
                _loading_show(player, "STYLIZING PHOTO", user_prompt or "AI portrait from webcam photo", "Starting…")
                data, mime, used, direct_edit, gerr = _generate_or_edit(
                    prompt, source_path=str(src_path), raw_prompt=prompt,
                    player=player, loading_title="STYLIZING PHOTO",
                )
                with _lock:
                    stale = is_async and _state["job_gen"] != my_gen
                if stale:
                    return ""
                if not data:
                    _loading_hide(player)
                    _show_on_hud(player, str(src_path), "WEBCAM PHOTO")
                    if is_async:
                        _say(player, f"Tell the user briefly in their own language that their real photo is on the HUD, but AI generation failed: {gerr}")
                    return outcome.failed(
                        "ai_photo_studio",
                        f"captured your photo and showed it on the HUD, but AI generation failed: {gerr}",
                        photo_path=str(src_path),
                        shown_original=True,
                    )
                _loading_show(player, "STYLIZING PHOTO", user_prompt or "AI portrait", "Saving image…")
                out = _save_bytes(data, "ai_photo", mime)
                title = str(params.get("title") or f"AI PHOTO ({used})")
                _remember(str(out), title, origin="DISK", prompt=prompt)
                _show_on_hud(player, str(out), title, before_path=str(src_path), before_title="ORIGINAL")
                if is_async:
                    _say(player, "Tell the user in one short sentence in their own language that their AI photo is ready on the HUD.")
                return outcome.done(
                    "ai_photo_studio",
                    action="capture_and_ai",
                    model=used,
                    direct_edit=direct_edit,
                    path=str(out),
                    original_path=str(src_path),
                    shown_in_hud=True,
                )

            with _lock:
                _state["job_gen"] += 1
                my_gen = _state["job_gen"]
            if _is_live_async(player, params):
                _loading_show(player, "STYLIZING PHOTO", user_prompt or "AI portrait from webcam photo", "Starting…")
                threading.Thread(target=_do_capture_ai, args=(my_gen, True), daemon=True, name="ai-photo-stylize").start()
                return (
                    "[IMAGE_GEN_STARTED] Photo captured and AI stylization is running on the HUD with an animated preview. "
                    "Tell the user in one short sentence in their own language that you are creating their AI image now, then wait for it to finish."
                )
            return _do_capture_ai(my_gen, False)

        if action in ("edit_current", "edit", "modify", "remix"):
            prompt = str(params.get("prompt") or "").strip()
            if not prompt:
                return outcome.failed("ai_photo_studio", "tell me what edit to apply (e.g. 'change background to christmas theme and add a santa hat')")
            explicit_path = str(params.get("image_path") or params.get("path") or "").strip()
            with _lock:
                src = explicit_path or _state["current_path"]
            if not src or not Path(src).exists():
                return outcome.failed(
                    "ai_photo_studio",
                    "no image is currently active in the HUD to edit — take a photo first (capture_hud) or pass image_path",
                )

            edit_prompt = (
                f"Edit this exact image while keeping the person's face, identity, and pose natural and recognizable. "
                f"Requested edit: {prompt}"
            )
            _log(player, f"Editing image: {prompt[:60]}...")

            def _do_edit(my_gen: int, is_async: bool) -> str:
                _loading_show(player, "EDITING IMAGE", prompt, "Starting…")
                data, mime, used, direct_edit, gerr = _generate_or_edit(
                    edit_prompt, source_path=src, raw_prompt=prompt,
                    player=player, loading_title="EDITING IMAGE",
                )
                with _lock:
                    stale = is_async and _state["job_gen"] != my_gen
                if stale:
                    return ""
                if not data:
                    _loading_hide(player)
                    if is_async:
                        _say(player, f"Tell the user briefly in their own language that editing the image failed: {gerr}")
                    return outcome.failed("ai_photo_studio", f"image edit failed across all providers: {gerr}")
                _loading_show(player, "EDITING IMAGE", prompt, "Saving image…")
                out = _save_bytes(data, "ai_edit", mime)
                title = str(params.get("title") or f"EDITED ({used})")
                _remember(str(out), title, origin="DISK", prompt=prompt)
                _show_on_hud(player, str(out), title, before_path=src, before_title="PREVIOUS")
                note = (
                    "direct pixel edit"
                    if direct_edit
                    else "re-imagined via Cloudflare text-to-image fallback (Gemini image edit was unavailable)"
                )
                if is_async:
                    _say(player, "Tell the user in one short sentence in their own language that the edited image is ready on the HUD.")
                return outcome.done(
                    "ai_photo_studio",
                    action="edit_current",
                    model=used,
                    direct_edit=direct_edit,
                    mode=note,
                    path=str(out),
                    shown_in_hud=True,
                )

            with _lock:
                _state["job_gen"] += 1
                my_gen = _state["job_gen"]
            if _is_live_async(player, params):
                _loading_show(player, "EDITING IMAGE", prompt, "Starting…")
                threading.Thread(target=_do_edit, args=(my_gen, True), daemon=True, name="ai-photo-edit").start()
                return (
                    f"[IMAGE_GEN_STARTED] Editing the image for '{prompt[:60]}' with an animated preview on the HUD. "
                    "Tell the user in one short sentence in their own language that you are editing the image now, then wait for it to finish."
                )
            return _do_edit(my_gen, False)

        if action in ("generate", "create", "draw", "text_to_image"):
            prompt = str(params.get("prompt") or "").strip()
            if not prompt:
                return outcome.failed("ai_photo_studio", "a prompt is required to generate an image")
            _log(player, f"Generating image: {prompt[:60]}...")

            def _do_gen(my_gen: int, is_async: bool) -> str:
                _loading_show(player, "GENERATING IMAGE", prompt, "Starting…")
                data, mime, used, _direct, gerr = _generate_or_edit(
                    prompt, source_path="", raw_prompt=prompt,
                    player=player, loading_title="GENERATING IMAGE",
                )
                with _lock:
                    stale = is_async and _state["job_gen"] != my_gen
                if stale:
                    return ""
                if not data:
                    _loading_hide(player)
                    if is_async:
                        _say(player, f"Tell the user briefly in their own language that image generation failed: {gerr}")
                    return outcome.failed("ai_photo_studio", f"image generation failed across all providers: {gerr}")
                _loading_show(player, "GENERATING IMAGE", prompt, "Saving image…")
                out = _save_bytes(data, "ai_gen", mime)
                title = str(params.get("title") or prompt[:36])
                _remember(str(out), title, origin="DISK", prompt=prompt)
                _show_on_hud(player, str(out), title)
                if is_async:
                    _say(player, f"Tell the user in one short sentence in their own language that their generated image '{title}' is now on the HUD.")
                return outcome.done(
                    "ai_photo_studio",
                    action="generate",
                    model=used,
                    path=str(out),
                    shown_in_hud=True,
                )

            with _lock:
                _state["job_gen"] += 1
                my_gen = _state["job_gen"]
            if _is_live_async(player, params):
                _loading_show(player, "GENERATING IMAGE", prompt, "Starting…")
                threading.Thread(target=_do_gen, args=(my_gen, True), daemon=True, name="ai-photo-gen").start()
                return (
                    f"[IMAGE_GEN_STARTED] Generating image for '{prompt[:60]}' with an animated preview on the HUD. "
                    "Tell the user in one short sentence in their own language that you are generating the image now, then wait for it to finish."
                )
            return _do_gen(my_gen, False)

        if action == "undo":
            with _lock:
                hist = _state["history"]
                if len(hist) < 2:
                    return outcome.failed("ai_photo_studio", "no earlier image version to go back to")
                hist.pop()
                prev = dict(hist[-1])
                _state["current_path"] = prev["path"]
                _state["current_title"] = prev["title"]
            _show_on_hud(player, prev["path"], prev["title"])
            return outcome.done("ai_photo_studio", action="undo", path=prev["path"], title=prev["title"])

        if action in ("show_history", "history", "gallery"):
            with _lock:
                hist = list(_state["history"])
            if not hist:
                return outcome.failed("ai_photo_studio", "no photos or generated images in this session yet")
            items = [
                {"source": h["path"], "local_path": h["path"], "title": h["title"], "caption": h.get("prompt", ""), "origin": "DISK"}
                for h in hist
                if Path(h["path"]).exists()
            ]
            if player is not None and hasattr(player, "show_images") and items:
                player.show_images(items, title="AI PHOTO STUDIO")
            return outcome.done("ai_photo_studio", action="show_history", count=len(items))

        if action == "models":
            models = _discover_gemini_image_models(force=bool(params.get("refresh", False)))
            cf_url, cf_key = _cloudflare_configured()
            cooling = [m for m in models if _cooling(m)]
            return outcome.done(
                "ai_photo_studio",
                action="models",
                provider=str(_setting("provider", "auto")),
                gemini_models=", ".join(models),
                cooling=", ".join(cooling) or "none",
                cloudflare_configured=bool(cf_url and cf_key),
            )

        if action in ("test_cloudflare", "test_cf"):
            data, mime, err, used_ref = _call_cloudflare("minimalist glowing blue arc reactor emblem on dark background")
            if data:
                out = _save_bytes(data, "cf_test", mime)
                _remember(str(out), "CLOUDFLARE TEST", origin="DISK")
                _show_on_hud(player, str(out), "CLOUDFLARE TEST")
                return outcome.done("ai_photo_studio", action="test_cloudflare", ok=True, bytes=len(data), edited=used_ref, path=str(out))
            return outcome.failed("ai_photo_studio", err)

        return outcome.failed(
            "ai_photo_studio",
            f"unknown action {action!r}",
            valid_actions="capture_hud, capture_and_ai, edit_current, generate, undo, show_history, models, test_cloudflare",
        )
    except Exception as exc:
        return outcome.failed("ai_photo_studio", f"ai_photo_studio error: {exc}")


PLUGIN = {
    "name": "ai_photo_studio",
    "brief": (
        "Take a photo of the user and show it in the MAIN JARVIS HUD UI (NOT Holo Desk), "
        "make it an AI image, generate AI images, or edit the current HUD image."
    ),
    "description": (
        "ALWAYS use this tool (NEVER holo_desk, NEVER screen_process alone) when the user asks to: "
        "'take my photo and put it in the HUD / HUD UI', 'take a picture of me and show it', "
        "'take a picture of me and make it an AI image', 'generate an AI image', or "
        "'edit the photo/image currently in the HUD' (e.g. 'change background to christmas theme and add a hat to my head'). "
        "Displays directly inside JARVIS's MAIN center HUD UI (the same surface as the reactor, camera feed, video and image gallery — NOT the separate Holo Desk window). "
        "Automatically tries available Gemini image models with fallback, plus an optional Cloudflare Workers AI endpoint in Plugin Settings. "
        "Actions: "
        "'capture_hud' (take a webcam photo of the user and put it directly in the main HUD UI), "
        "'capture_and_ai' (take a webcam photo of the user, make it an AI image, show in main HUD UI), "
        "'edit_current' (edit the currently displayed HUD image using 'prompt'), "
        "'generate' (create a new AI image from 'prompt' and show in main HUD UI), "
        "'undo' (revert to previous image), 'show_history' (open session images in main HUD gallery), "
        "'models' (list available Gemini image models & Cloudflare status), "
        "'test_cloudflare' (test the configured Cloudflare Workers endpoint)."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "capture_hud | capture_and_ai | edit_current | generate | undo | show_history | models | test_cloudflare",
            },
            "prompt": {
                "type": "STRING",
                "description": "Style, edit instruction (e.g. 'change background to christmas theme and add a santa hat'), or generation prompt.",
            },
            "image_path": {
                "type": "STRING",
                "description": "Optional explicit local image path to edit instead of the current HUD image.",
            },
            "title": {
                "type": "STRING",
                "description": "Optional title displayed above the image in the HUD.",
            },
            "refresh": {
                "type": "BOOLEAN",
                "description": "Force re-discovering Gemini image models for action='models'.",
            },
        },
        "required": ["action"],
    },
    "handler": run,
}
