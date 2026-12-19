"""
Planet Watch — the planet on the HUD, steered by voice: a globe you can spin
and zoom into, maps down to street level, earthquakes and disasters as they
are reported, live aircraft, the aurora, the weather and the ISS overhead.

Inspired by God's Eye View (Bilawal Sidhu's open-source spatial-intelligence
globe) — not a port of it: nothing here runs a web app. The same kind of open
data, asked for by voice and drawn where the avatar sits. When nothing has
been asked for, the HUD is exactly what it always is.

    "show me the world"                → a globe lit by the real Sun, with today's
                                         strong quakes, current disasters, the ISS
                                         and the aurora on the night side
    "zoom in" · "closer" · "go north"  → the SAME view moves: the globe grows
    "spin the globe" · "go back"         until its curve fills the screen, then
                                         becomes a map, down to street level
    "show me Tokyo" / "satellite view" → a map with the local time, the weather,
                                         sunrise and sunset there, live aircraft
    "any earthquakes near me?"         → EMSC + USGS, merged
    "tell me if there is a quake over 4 within 300 km"
                                       → a background watch that speaks up
    "any disasters right now?"         → cyclones, floods, volcanoes, wildfires,
                                         droughts (GDACS alert levels + NASA EONET)
    "how far is Istanbul from Tokyo?"  → the great-circle route, drawn, with the
                                         flight time and the time difference
    "can I see the northern lights?"   → the aurora forecast from NOAA
    "where is the ISS?" / "when can I see it?" / "remind me before it passes"
    "show me all the satellites"       → every object in orbit (~17 000) moving live,
                                         coloured by orbit (LEO, MEO, GEO, HEO),
                                         dimmed in the Earth's shadow
    "show me Starlink" / "where is HST?"
                                       → one constellation, or one object with its
                                         orbit and card (height, speed, period...)
    "show me Japan" (country)          → the country lit up and outlined, its flag,
                                         capital, people, area, currency, languages
                                         and local time - in the user's language
    City lights glow on the night side of the globe.
    "let me control it with my hands"  → the camera follows the hands (_planet_hands.py):
                                         pinch and move turns the planet, two hands
                                         zoom, a quick pinch selects, a held pinch
                                         drops a pin - two pins give the route with
                                         its distance and flight time; a fist clears

THE VIEW IS LIVE (_planet_live.py)
    It opens over the centre of the HUD and is moved by hand as well as by
    voice: drag and fling, wheel or pinch to zoom toward the cursor — from the
    whole globe down to streets — double-click, arrows and + / -, hover for a
    card, click to fly there, buttons for zoom, home, satellite and each layer.
    It fades in over the HUD without touching JARVIS's window (no flicker, full
    screen stays full screen). The globe is drawn by the GPU offscreen (full
    screen 2560×1440: ~60 fps while dragging, ~11 ms a frame), the map from
    tiles; nothing redraws while nothing moves. Without a
    GPU the same view runs on the CPU; "pictures" in the settings brings back
    still images (_planet_view.py), which are also what the alerts use when
    the view is closed. Anything else taking the centre — a video, the camera
    — closes the view.

REQUIREMENTS
    Nothing for the globe, maps, quakes, disasters, aircraft, aurora, weather
    and routes — no account, no key. ISS pass predictions need one small
    library, the standard NORAD orbit model:

        pip install sgp4

    Without it the plugin still shows where the ISS is (from wheretheiss.at),
    and anything that needs a prediction says the exact command to run for the
    Python that runs JARVIS. No restart is needed after installing it.

DATA (all public and keyless; timings measured 2026-09-21)
    Earthquakes   EMSC seismicportal.eu (0.5 s) + USGS (0.4 s), one entry per quake
    Disasters     GDACS (7 s — so it is fetched in the background and kept for
                  15 minutes) + NASA EONET (4.5 s, the same way)
    Aircraft      adsb.lol community ADS-B (0.5 s), only on maps (250 NM limit)
    Aurora        NOAA SWPC OVATION grid and the planetary Kp index
    Weather       MET Norway through core/cloud (cached per point); sunrise and
                  sunset worked out here; the time zone from the coordinates.
                  Open-Meteo only in an app without that code (non-commercial)
    ISS           TLE from wheretheiss.at, CelesTrak second (12-15 s that day)
    Satellites    CelesTrak's active catalogue (17 s, 7 MB, kept 6 h; CelesTrak
                  answers 403 to a repeated download), SatNOGS when there is none
    City lights   NASA GIBS VIIRS Black Marble, one 4096 x 2048 picture, kept
    Countries     Natural Earth 1:50m outlines; facts from Wikidata (capital,
                  people, area, languages, flag) in the user's language; names,
                  currencies and time zones from CLDR (Babel)
    Globe / maps  Natural Earth outlines once (108 KB); the globe NASA's Blue Marble;
                  maps: in a subscription NASA (wide) + the relay's Esri key
                  (close-ups, backend/relay.py /v1/maps), else Esri's keyless
                  basemaps; credited
    Places        OpenStreetMap's geocoder, any language, cached

EARTHQUAKE AND DISASTER REPORTS ARE NOT WARNINGS
    They are published after the fact. The plugin says that one happened, never
    that one is coming; the model is told so in every result that could be read
    otherwise.

YOUR LOCATION
    ⚙ → PLUGIN SETTINGS → PLANET WATCH: coordinates or a place name in any
    language. Left empty, the location saved for Aircraft report is used.

NOTHING HERE KNOWS A LANGUAGE
    Results are facts — numbers, codes, names as published — and the assistant
    says them in the user's language. Pictures use numbers, arrows and symbols.

TO RUN THE QUAKE WATCH FROM START-UP
    Add a routine that runs at start-up with the instruction to start the
    earthquake watch — a plugin's thread does not outlive the app.
"""
from __future__ import annotations

# ── Embedded helper module loader (auto-generated single-file bundle) ─────────
def _install_embedded_plugins(payloads: dict[str, str], plugin_file: str, plugin_mod_name: str) -> None:
    import base64
    import importlib.abc
    import importlib.util
    import sys
    import types
    import zlib
    from pathlib import Path

    plugins_dir = str(Path(plugin_file).resolve().parent)
    pkg = sys.modules.get("plugins")
    if pkg is None:
        pkg = types.ModuleType("plugins")
        pkg.__path__ = [plugins_dir]
        pkg.__package__ = "plugins"
        sys.modules["plugins"] = pkg
    elif hasattr(pkg, "__path__") and plugins_dir not in pkg.__path__:
        pkg.__path__.append(plugins_dir)

    if "." in plugin_mod_name:
        p_name, short = plugin_mod_name.rsplit(".", 1)
        parent = sys.modules.get(p_name)
        cur_mod = sys.modules.get(plugin_mod_name)
        if parent is not None and cur_mod is not None:
            setattr(parent, short, cur_mod)

    registry = getattr(sys, "_jarvis_embedded_plugins", None)
    if registry is None:
        registry = {}
        sys._jarvis_embedded_plugins = registry
    for mod_name, b64_blob in payloads.items():
        if mod_name not in registry:
            src = zlib.decompress(base64.b64decode(b64_blob.encode("ascii"))).decode("utf-8")
            registry[mod_name] = (src, plugin_file)

    class _EmbeddedLoader(importlib.abc.Loader):
        def __init__(self, fullname: str):
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            src, origin = registry[self.fullname]
            module.__file__ = origin
            module.__package__ = self.fullname.rpartition(".")[0]
            if "." in self.fullname:
                p_name, c_name = self.fullname.rsplit(".", 1)
                parent = sys.modules.get(p_name)
                if parent is not None:
                    setattr(parent, c_name, module)
            code = compile(src, f"<embedded:{self.fullname}@{origin}>", "exec")
            exec(code, module.__dict__)

    class _EmbeddedFinder(importlib.abc.MetaPathFinder):
        _is_jarvis_embedded_finder = True

        def find_spec(self, fullname, path=None, target=None):
            if fullname in registry:
                return importlib.util.spec_from_loader(fullname, _EmbeddedLoader(fullname))
            return None

    if not any(getattr(f, "_is_jarvis_embedded_finder", False) for f in sys.meta_path):
        sys.meta_path.append(_EmbeddedFinder())

_EMBEDDED_PAYLOADS = {
    'plugins._hands': (
        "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"
        "4ZjeiTp3ji4y96iiY2hWWy39G0xCe53/D2SnB5c="
    ),
    'plugins._planet_hands': (
        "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"
    ),
    'plugins._planet_live': (
        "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"
    ),
    'plugins._planet_view': (
        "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"
        "zO3kDyFvRHpbm/DpP4JXntcoyv1VoSv/PzPuHc0="
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import calendar
import importlib.util
import json
import math
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional

import numpy as np
from memory.config_manager import get_assistant_name
from core.paths import APP_ID

try:
    from plugins import _planet_view as view
except ImportError:  # loaded outside the package
    import _planet_view as view  # type: ignore

_NS = "planet_watch"
try:
    from core.paths import data_dir as _data_dir
except ImportError:          # a core older than core/paths.py
    _data_dir = lambda: Path(__file__).resolve().parent.parent

BASE_DIR = _data_dir()
CACHE_FILE = BASE_DIR / "memory" / "planet_watch_cache.json"
OUT_DIR = BASE_DIR / "reports" / "planet_watch"
_UA = f"{APP_ID}-planet_watch/1.0 (open-source desktop assistant plugin)"

_EMSC = "https://www.seismicportal.eu/fdsnws/event/1/query"
_USGS = "https://earthquake.usgs.gov/fdsnws/event/1/query"
_GDACS = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP"
_EONET = "https://eonet.gsfc.nasa.gov/api/v3/events?status=open&days=30&limit=500"
_OVATION = "https://services.swpc.noaa.gov/json/ovation_aurora_latest.json"
_KP = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
_KP_FORECAST = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index-forecast.json"
_METEO = "https://api.open-meteo.com/v1/forecast"
_ADSB = "https://api.adsb.lol/v2/point/{lat:.4f}/{lon:.4f}/{nm}"
_ISS_ID = 25544
_TLE_SOURCES = (
    ("wheretheiss.at", f"https://api.wheretheiss.at/v1/satellites/{_ISS_ID}/tles"),
    ("CelesTrak", f"https://celestrak.org/NORAD/elements/gp.php?CATNR={_ISS_ID}&FORMAT=TLE"),
)
_WTIA = f"https://api.wheretheiss.at/v1/satellites/{_ISS_ID}"
_TLE_TTL = 12 * 3600
_EARTH_KM = 6371.0
_KM_PER_DEG = 111.195
_WORLD_MIN_MAG = 4.5
_ALERTS_PER_HOUR = 6
_MIN_WATCH_INTERVAL = 60.0          # both services are free; one poll a minute at most

# The view's "span" is half its height in km. The globe shows the whole
# hemisphere at 6371; below MAP_SPAN the same view continues as a map.
MAP_SPAN = 2600.0
MIN_SPAN, MAX_SPAN = 0.4, 48000.0           # far enough out to see the geostationary ring
AIRCRAFT_SPAN = 450.0               # adsb.lol answers for 250 NM around a point
LAYERS = ("quakes", "events", "aircraft", "iss", "aurora", "weather", "satellites", "lights")
_DIRECTIONS = {"n": 0, "north": 0, "ne": 45, "northeast": 45, "e": 90, "east": 90,
               "se": 135, "southeast": 135, "s": 180, "south": 180, "sw": 225, "southwest": 225,
               "w": 270, "west": 270, "nw": 315, "northwest": 315,
               "up": 0, "down": 180, "left": 270, "right": 90}


# ─────────────────────────────────────────────────────────────────────────────
# Settings
# ─────────────────────────────────────────────────────────────────────────────

def _sgp4_ok() -> bool:
    return importlib.util.find_spec("sgp4") is not None


def _install_command() -> str:
    """pip for the Python that runs JARVIS — a bare 'pip' can belong to another.
    pythonw is swapped for python so the command shows its output."""
    exe = Path(sys.executable)
    if exe.stem.lower() == "pythonw":
        exe = exe.with_name("python" + exe.suffix)
    return f'"{exe}" -m pip install sgp4'


def _test_settings(values: dict) -> tuple[bool, str]:
    """TEST: resolve the location and ask every source once."""
    values = values or {}
    typed = str(values.get("location") or "").strip()
    # What was typed is what is tested — falling back to another saved location
    # here would pass a place that does not exist.
    place = _resolve_location(typed, force=True) if typed else _resolve_location()
    if not place:
        return False, ("Location not found — enter coordinates like 41.0082, 28.9784 or a place name."
                       if typed else "No location set here or in Aircraft report.")
    radius = _num(values.get("quake_radius_km"), 500)
    with ThreadPoolExecutor(max_workers=5) as pool:
        fq = pool.submit(fetch_quakes, place["lat"], place["lon"], radius, 2.5, time.time() - 86400)
        fi = pool.submit(iss_state)
        fw = pool.submit(weather, place["lat"], place["lon"])
        fe = pool.submit(_events_feed.get, 25.0)
        fa = pool.submit(fetch_aircraft, place["lat"], place["lon"], 50.0)
        quakes, sources, problem = fq.result()
        state, wx, events, planes = fi.result(), fw.result(), fe.result(), fa.result()
    parts = [f"{place['name']} ({place['lat']:.4f}, {place['lon']:.4f})"]
    if quakes is None:
        parts.append(f"earthquake services not answering ({problem})")
    else:
        parts.append(f"{len(quakes)} quake{'' if len(quakes) == 1 else 's'} M≥2.5 within {radius:g} km "
                     f"in 24 h ({'+'.join(sources)})")
    parts.append(f"weather {wx['temp']:.0f} °C" if wx else "weather service not answering")
    parts.append(f"{len(events)} current disasters" if events is not None else "disaster feeds not answering")
    parts.append(f"{len(planes)} aircraft within 50 km" if planes is not None else "aircraft feed not answering")
    if state:
        parts.append(f"ISS at {state['lat']:.1f}, {state['lon']:.1f} ({state['source']})")
    parts.append("orbit library ✓" if _sgp4_ok() else f"passes need: {_install_command()}")
    parts.append("world outlines ✓" if view.world_available() else "world outlines not downloaded")
    return quakes is not None, " · ".join(parts)


PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "⊕  PLANET WATCH",
    "fields": [
        {"key": "location", "label": "Your location — coordinates or a place name "
                                     "(empty: the one saved for Aircraft report)",
         "type": "text", "placeholder": "41.0082, 28.9784   or   Kadıköy, İstanbul"},
        {"key": "view_mode", "label": "View: live (move it with the mouse, GPU) or still pictures",
         "type": "choice", "options": ["live", "pictures"], "default": "live"},
        {"key": "map_style", "label": "Map style", "type": "choice",
         "options": ["dark", "satellite", "offline"], "default": "dark"},
        {"key": "units", "label": "Units", "type": "choice",
         "options": ["metric", "imperial"], "default": "metric"},
        {"key": "show_events", "label": "Show disasters (cyclones, floods, volcanoes, fires)",
         "type": "toggle", "default": True},
        {"key": "show_aircraft", "label": "Show live aircraft on close-up maps",
         "type": "toggle", "default": True},
        {"key": "show_aurora", "label": "Show the aurora on the globe", "type": "toggle", "default": True},
        {"key": "show_lights", "label": "Show city lights on the night side", "type": "toggle", "default": True},
        {"key": "hands_preview", "label": "Hand control: show the camera picture with the hands",
         "type": "toggle", "default": True},
        {"key": "quake_radius_km", "label": "Earthquakes 'near me' and the watch: radius (km)",
         "type": "choice", "options": ["100", "250", "500", "1000", "2000"], "default": "500"},
        {"key": "quake_min_mag", "label": "Watch: alert from magnitude",
         "type": "choice", "options": ["2.5", "3", "3.5", "4", "4.5", "5", "5.5", "6"],
         "default": "4"},
        {"key": "quake_global", "label": "Watch: also any quake worldwide from magnitude",
         "type": "choice", "options": ["off", "6", "6.5", "7", "7.5"], "default": "off"},
        {"key": "quake_interval", "label": "Watch: check every (seconds)",
         "type": "choice", "options": ["60", "120", "300"], "default": "60"},
        {"key": "show_on_alert", "label": "Watch: show the map when it alerts (never over a video)",
         "type": "toggle", "default": True},
        {"key": "pass_min_el", "label": "ISS passes: lowest useful height above the horizon (°)",
         "type": "choice", "options": ["10", "20", "30"], "default": "10"},
        {"key": "remind_minutes", "label": "ISS reminder: minutes before",
         "type": "choice", "options": ["2", "5", "10", "15"], "default": "5"},
    ],
    "action": {"label": "TEST", "run": _test_settings},
}


def _setting(key: str, default: Any = "", ns: str = _NS) -> Any:
    try:
        from memory.config_manager import get_plugin_setting
        value = get_plugin_setting(ns, key, default)
    except Exception:
        return default
    return default if value in (None, "") else value


def _num(value: Any, default: float) -> float:
    try:
        if isinstance(value, str):
            value = value.strip().replace(",", ".")
        number = float(value)
        return number if math.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def _flag(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str) and value.strip():
        return value.strip().lower() in ("1", "true", "yes", "on")
    return default


def _print(text: str) -> None:
    try:
        print(f"[planet_watch] {text}")
    except Exception:
        pass


def _log(player, text: str) -> None:
    _print(text)
    if player:
        try:
            player.write_log(f"{get_assistant_name()}: {text}")
        except Exception:
            pass


def _outcome():
    try:
        from core import outcome
        return outcome
    except Exception:
        return None


def _clean(facts: dict) -> dict:
    """Drop what says nothing. A zero stays — "0 earthquakes" is an answer —
    which is why this is not `v not in (None, "", [], False)`: 0 == False."""
    return {k: v for k, v in facts.items()
            if not (v is None or v is False or (isinstance(v, (str, list, dict)) and not v))}


def _done(**facts) -> str:
    o = _outcome()
    facts = _clean(facts)
    return o.done(_NS, **facts) if o else json.dumps({"status": "done", **facts}, ensure_ascii=False)


def _failed(reason: str, **facts) -> str:
    o = _outcome()
    return o.failed(_NS, reason, **_clean(facts)) if o else f"status=failed reason={reason}"


def _ask(question: str, **facts) -> str:
    o = _outcome()
    return o.ask(_NS, question, **_clean(facts)) if o else f"status=ask question={question}"


def _accent() -> str:
    try:
        cfg = json.loads((BASE_DIR / "config" / "api_keys.json").read_text(encoding="utf-8"))
        colour = str(cfg.get("ui_color") or "")
        if re.fullmatch(r"#[0-9a-fA-F]{6}", colour):
            return colour
    except Exception:
        pass
    return "#38d6ff"


def _units() -> str:
    return "imperial" if str(_setting("units", "metric")) == "imperial" else "metric"


def _default_style() -> str:
    style = str(_setting("map_style", "dark")).strip().lower()
    return style if style in ("dark", "satellite", "offline") else "dark"


# ─────────────────────────────────────────────────────────────────────────────
# Small formats
# ─────────────────────────────────────────────────────────────────────────────

def fmt_km(km: Optional[float], units: str) -> str:
    if km is None:
        return "?"
    if units == "imperial":
        mi = km / 1.609344
        if mi < 0.5:
            return f"{km * 3280.84:,.0f} ft".replace(",", " ")
        return f"{mi:.1f} mi" if mi < 10 else f"{mi:,.0f} mi".replace(",", " ")
    if km < 1:
        return f"{km * 1000:.0f} m"
    return f"{km:.1f} km" if km < 10 else f"{km:,.0f} km".replace(",", " ")


def fmt_speed(kmh: float, units: str) -> str:
    if units == "imperial":
        return f"{kmh / 1.609344:,.0f} mph".replace(",", " ")
    return f"{kmh:,.0f} km/h".replace(",", " ")


def fmt_temp(c: float, units: str) -> str:
    return f"{c * 9 / 5 + 32:.0f} °F" if units == "imperial" else f"{c:.1f} °C"


def fmt_ago(seconds: float) -> str:
    """SI symbols only: 12 min, 3 h, 2 d."""
    seconds = max(0.0, seconds)
    if seconds < 3600:
        return f"{max(1, round(seconds / 60))} min"
    if seconds < 2 * 86400:
        return f"{seconds / 3600:.0f} h"
    return f"{seconds / 86400:.0f} d"


def _local(ts: float) -> datetime:
    return datetime.fromtimestamp(ts).astimezone()


def _iso(ts: float) -> str:
    return _local(ts).isoformat(timespec="minutes")


def _hm(ts: float) -> str:
    return _local(ts).strftime("%H:%M")


def _offset_text(seconds: float) -> str:
    minutes = int(round(seconds / 60))
    sign = "+" if minutes >= 0 else "−"
    return f"UTC{sign}{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d}"


def _stamp() -> dict:
    now = _local(time.time())
    off = now.utcoffset()
    return {"stamp_time": f"{now:%H:%M}  {_offset_text(off.total_seconds() if off else 0)}",
            "stamp_date": f"{now:%Y-%m-%d}"}


_TS_RE = re.compile(r"(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::(\d\d))?(?:\.(\d+))?")


def _parse_utc(text: str) -> Optional[float]:
    """An ISO time in UTC — written by hand because older Pythons' fromisoformat
    rejects both 'Z' and a one-digit fraction, and EMSC sends both."""
    m = _TS_RE.search(str(text or ""))
    if not m:
        return None
    y, mo, d, h, mi = (int(g) for g in m.groups()[:5])
    s = int(m.group(6) or 0)
    frac = float("0." + m.group(7)) if m.group(7) else 0.0
    try:
        return calendar.timegm((y, mo, d, h, mi, s, 0, 0, 0)) + frac
    except (ValueError, OverflowError):
        return None


def _utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


_COMPASS = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")
_ARROWS = ("↑", "↗", "→", "↘", "↓", "↙", "←", "↖")


def compass(deg: float) -> str:
    return _COMPASS[int((deg % 360) / 22.5 + 0.5) % 16]


def arrow(deg: float) -> str:
    return _ARROWS[int((deg % 360) / 45 + 0.5) % 8]


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * _EARTH_KM * math.asin(min(1.0, math.sqrt(a)))


def bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def _midpoint(a: tuple, b: tuple) -> tuple[float, float]:
    return view.great_circle(a, b, 2)[1]


# ─────────────────────────────────────────────────────────────────────────────
# Network and caches
# ─────────────────────────────────────────────────────────────────────────────

_cache_lock = threading.Lock()


def _load_cache() -> dict:
    try:
        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_cache(data: dict) -> None:
    """Atomic write. On Windows the final rename is refused while anything —
    an antivirus scan, an indexer — has the file open (seen: WinError 5), so it
    is tried a few times before giving up."""
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as exc:
        _print(f"cache not saved: {exc}")
        return
    for attempt in range(5):
        try:
            tmp.replace(CACHE_FILE)
            return
        except PermissionError:
            time.sleep(0.05 * (attempt + 1))
        except Exception as exc:
            _print(f"cache not saved: {exc}")
            return
    _print("cache not saved: the file stayed locked")


def _get(url: str, timeout: float = 10.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(12_000_000)


def _get_json(url: str, timeout: float = 10.0) -> Any:
    raw = _get(url, timeout)
    if not raw.strip():                      # FDSN answers 204 with no body for "none"
        return None
    return json.loads(raw.decode("utf-8"))


class _Feed:
    """A slow public feed kept fresh in the background.

    `get(wait)` returns what is known at once when it is fresh — or stale but
    still usable — and starts a refresh; with nothing known yet it waits up to
    `wait` seconds for the first answer. GDACS takes ~7 s to answer, and nobody
    should wait 7 s for a globe."""

    def __init__(self, name: str, fetch: Callable[[], Any], ttl: float):
        self.name, self.fetch, self.ttl = name, fetch, ttl
        self.lock = threading.Lock()
        self.value: Any = None
        self.at = 0.0
        self.busy: Optional[threading.Event] = None

    def _run(self, done: threading.Event) -> None:
        try:
            value = self.fetch()
            with self.lock:
                self.value, self.at = value, time.time()
        except Exception as exc:
            _print(f"{self.name} not fetched: {type(exc).__name__}: {exc}")
        finally:
            with self.lock:
                self.busy = None
            done.set()

    def refresh(self) -> threading.Event:
        with self.lock:
            if self.busy is None:
                self.busy = threading.Event()
                threading.Thread(target=self._run, args=(self.busy,), daemon=True,
                                 name=f"planet-{self.name}").start()
            return self.busy

    def get(self, wait: float = 0.0) -> Any:
        with self.lock:
            value, age = self.value, time.time() - self.at
        if value is not None and age < self.ttl:
            return value
        done = self.refresh()
        if value is not None and age < 6 * self.ttl:
            return value
        if wait > 0:
            done.wait(wait)
            with self.lock:
                return self.value
        return value


class _Memo:
    """A small time-limited memo for fast feeds asked about many places."""

    def __init__(self, ttl: float, size: int = 64):
        self.ttl, self.size = ttl, size
        self.lock = threading.Lock()
        self.data: dict = {}

    def get(self, key, fetch: Callable[[], Any]) -> Any:
        now = time.time()
        with self.lock:
            hit = self.data.get(key)
        if hit and now - hit[0] < self.ttl:
            return hit[1]
        value = fetch()
        if value is not None:
            with self.lock:
                self.data[key] = (now, value)
                if len(self.data) > self.size:
                    oldest = min(self.data, key=lambda k: self.data[k][0])
                    self.data.pop(oldest, None)
        return value


# OpenStreetMap's geocoder asks for one request a second at most.
_nominatim_lock = threading.Lock()
_nominatim_last = [0.0]


def _nominatim(path: str, params: dict) -> Any:
    with _nominatim_lock:
        wait = 1.1 - (time.time() - _nominatim_last[0])
        if wait > 0:
            time.sleep(wait)
        _nominatim_last[0] = time.time()
    # names in the interface's language (OpenStreetMap's own name: local)
    params = dict(params)
    params.setdefault("accept-language", _language_code())
    try:
        from core import cloud
        base = cloud.geocoder_base()          # the relay may name another (Nominatim's policy)
    except (ImportError, AttributeError):
        base = "https://nominatim.openstreetmap.org"
    url = f"{base}/{path}?" + urllib.parse.urlencode(params)
    return _get_json(url, timeout=10)


# ─────────────────────────────────────────────────────────────────────────────
# Location
# ─────────────────────────────────────────────────────────────────────────────

def parse_coordinates(text: str) -> Optional[tuple[float, float]]:
    """'41.0082, 28.9784', '41,0082; 28,9784', '41.0082 N 28.9784 E' — a decimal
    comma is common in half the world, so it is accepted."""
    parts = re.findall(r"[+-]?\d+(?:[.,]\d+)?", text or "")
    if len(parts) == 4 and all(re.fullmatch(r"[+-]?\d+", p) for p in parts):
        parts = [f"{parts[0]}.{parts[1]}", f"{parts[2]}.{parts[3]}"]
    if len(parts) != 2:
        return None
    rest = re.sub(r"[+-]?\d+(?:[.,]\d+)?", "", text)
    if re.search(r"[^\s,;°NSEWnsew]", rest):
        return None                          # there are words too — a place name
    try:
        lat, lon = (float(p.replace(",", ".")) for p in parts)
    except ValueError:
        return None
    if re.search(r"[Ss]", rest):
        lat = -abs(lat)
    if re.search(r"[Ww]", rest):
        lon = -abs(lon)
    if -90 <= lat <= 90 and -180 <= lon <= 180:
        return lat, lon
    return None


def _resolve_location(text: str = "", force: bool = False) -> Optional[dict]:
    """{"lat", "lon", "name", "label", "extent_km"} or None.

    With no text: this plugin's saved location, else Aircraft report's.
    `extent_km` is half the diagonal of the place's own bounding box — what
    "show me <a country>" should fit — or None for a bare coordinate.
    """
    text = (text or str(_setting("location", ""))
            or str(_setting("location", "", ns="aircraft_report"))).strip()
    if not text:
        return None
    coords = parse_coordinates(text)
    if coords:
        name = f"{coords[0]:.4f}, {coords[1]:.4f}"
        return {"lat": coords[0], "lon": coords[1], "name": name,
                "label": _coordinate_label(coords[0], coords[1]) or name, "extent_km": None}
    with _cache_lock:
        hit = (_load_cache().get("places") or {}).get(f"{text}|{_language_code()}")
    if hit and not force and "view_km" in hit:        # older entries lack view_km: look again
        return hit
    try:
        found = _nominatim("search", {"q": text, "format": "jsonv2", "limit": 1})
    except Exception as exc:
        _print(f"place lookup failed: {exc}")
        return hit
    if not found:
        return None
    first = found[0]
    lat, lon = float(first["lat"]), float(first["lon"])
    extent = None
    try:
        s, n, w, e = (float(x) for x in first.get("boundingbox") or [])
        extent = max(0.5, min(3000.0, distance_km(s, w, n, e) / 2))
    except (TypeError, ValueError):
        pass
    display = str(first.get("display_name") or text)
    place = {"lat": lat, "lon": lon, "name": display[:90],
             "label": (first.get("name") or display.split(",")[0]).strip()[:40],
             "extent_km": extent,
             "view_km": _view_size(str(first.get("addresstype") or first.get("type") or ""),
                                   int(_num(first.get("place_rank"), 16)), extent)}
    with _cache_lock:
        cache = _load_cache()
        cache.setdefault("places", {})[f"{text}|{_language_code()}"] = place
        _save_cache(cache)
    return place


_KIND_KM = {"country": None, "state": 250.0, "region": 250.0, "province": 250.0,
            "state_district": 120.0, "county": 60.0, "city": 30.0, "municipality": 30.0,
            "town": 12.0, "city_district": 8.0, "borough": 8.0, "village": 4.0, "suburb": 4.0,
            "quarter": 2.5, "neighbourhood": 2.0, "island": None, "archipelago": None}


def _view_size(kind: str, rank: int, extent: Optional[float]) -> float:
    """How far a view of this place should reach (half its height, km).

    Measured: Tokyo is an 'administrative city' whose bounding box runs to
    islands 1000 km south, so "show me Tokyo" opened a 2900 km map. The kind
    of place caps the box; a country or an island uses the box itself."""
    cap = _KIND_KM.get(kind.lower(), "rank")
    if cap == "rank":
        cap = None if rank <= 4 else 250.0 if rank <= 8 else 30.0 if rank <= 16 else 4.0 if rank <= 22 else 1.2
    if cap is None:
        return max(20.0, extent or 800.0)
    return max(0.8, min(cap, extent or cap))


def _coordinate_label(lat: float, lon: float) -> Optional[str]:
    """A name for bare coordinates on the HUD — the district or town, as
    OpenStreetMap writes it locally. Looked up once, then kept."""
    key = f"{lat:.4f},{lon:.4f}|{_language_code()}"
    with _cache_lock:
        labels = _load_cache().get("labels") or {}
    if key in labels:
        return labels[key] or None
    try:
        data = _nominatim("reverse", {"lat": f"{lat:.5f}", "lon": f"{lon:.5f}",
                                      "format": "jsonv2", "zoom": 12})
        address = (data or {}).get("address") or {}
        label = next((address[k] for k in ("city_district", "town", "suburb", "village", "city",
                                           "municipality", "county", "state") if address.get(k)), "")
    except Exception:
        return None                                   # offline: try again next time
    with _cache_lock:
        cache = _load_cache()
        cache.setdefault("labels", {})[key] = str(label)[:40]
        _save_cache(cache)
    return str(label)[:40] or None



_under_memo = _Memo(ttl=7 * 86400, size=256)


def what_is_under(lat: float, lon: float, span_km: float) -> Optional[str]:
    """The name of what the middle of the view shows, at a level that fits how
    far away the view is: a country from space, a street close up. None over
    open water — the model names the sea from the coordinates."""
    zoom = 3 if span_km > 1500 else 5 if span_km > 300 else 8 if span_km > 60 else 10 if span_km > 8 else 14
    key = (round(lat, 1 if zoom < 8 else 3), round(lon, 1 if zoom < 8 else 3), zoom, _language_code())

    def fetch():
        try:
            data = _nominatim("reverse", {"lat": f"{lat:.5f}", "lon": f"{lon:.5f}",
                                          "format": "jsonv2", "zoom": zoom})
        except Exception:
            return None
        if not isinstance(data, dict) or data.get("error"):
            return ""
        parts = [x.strip() for x in str(data.get("display_name") or "").split(",") if x.strip()]
        return ", ".join(parts[:2] + ([parts[-1]] if len(parts) > 2 else []))[:120]
    found = _under_memo.get(key, fetch)
    return found or None



def _home() -> Optional[dict]:
    return _resolve_location()


def _place(parameters: dict, key: str = "place") -> tuple[Optional[dict], bool]:
    """(place, named) — the place the user named under `key`, or their own location."""
    spoken = str(parameters.get(key) or (parameters.get("location") if key == "place" else "") or "").strip()
    if spoken:
        found = _resolve_location(spoken)
        if found:
            return found, True
    return _home(), False


def _need_location(what: str) -> str:
    return _ask(f"the user's location is not set and {what} needs one — ask them to enter it in "
                "Settings → Plugin settings → Planet watch (coordinates or a place name), or to "
                "name a place now and pass it as 'place'",
                reason="no location configured")


# ─────────────────────────────────────────────────────────────────────────────
# Earthquakes — EMSC and USGS, merged
# ─────────────────────────────────────────────────────────────────────────────

def _in_euromed(lat: float, lon: float) -> bool:
    """Where EMSC's own network is densest, its reading is the one kept."""
    return 25.0 <= lat <= 75.0 and -35.0 <= lon <= 65.0


def _q_emsc(since: float, min_mag: float, lat=None, lon=None, radius_km=None) -> list:
    params = {"format": "json", "start": _utc_iso(since), "minmag": f"{min_mag:.1f}",
              "limit": 500, "orderby": "time"}
    if lat is not None:
        params.update(lat=f"{lat:.4f}", lon=f"{lon:.4f}",
                      maxradius=f"{min(180.0, radius_km / _KM_PER_DEG):.3f}")
    data = _get_json(_EMSC + "?" + urllib.parse.urlencode(params), timeout=12)
    out = []
    for f in (data or {}).get("features") or []:
        p = f.get("properties") or {}
        evtype = str(p.get("evtype") or "").lower()
        if evtype and evtype not in ("ke", "se"):        # known / suspected earthquake
            continue
        ts = _parse_utc(p.get("time"))
        if ts is None or p.get("lat") is None or p.get("lon") is None:
            continue
        unid = str(p.get("unid") or f.get("id") or "")
        out.append({"id": f"emsc:{unid}", "src": "EMSC", "time": ts,
                    "mag": _num(p.get("mag"), float("nan")), "magtype": str(p.get("magtype") or ""),
                    "depth_km": _num(p.get("depth"), float("nan")),
                    "lat": float(p["lat"]), "lon": float(p["lon"]),
                    "region": str(p.get("flynn_region") or "").strip(),
                    "url": f"https://www.seismicportal.eu/eventdetails.html?unid={unid}" if unid else "",
                    "tsunami": False, "felt": None, "alert": None})
    return out


def _q_usgs(since: float, min_mag: float, lat=None, lon=None, radius_km=None) -> list:
    params = {"format": "geojson", "starttime": _utc_iso(since), "minmagnitude": f"{min_mag:.1f}",
              "orderby": "time", "limit": 500, "eventtype": "earthquake"}
    if lat is not None:
        params.update(latitude=f"{lat:.4f}", longitude=f"{lon:.4f}",
                      maxradiuskm=f"{min(20001.6, radius_km):.1f}")
    data = _get_json(_USGS + "?" + urllib.parse.urlencode(params), timeout=12)
    out = []
    for f in (data or {}).get("features") or []:
        p = f.get("properties") or {}
        c = (f.get("geometry") or {}).get("coordinates") or []
        if len(c) < 2 or p.get("time") is None:
            continue
        out.append({"id": f"usgs:{f.get('id')}", "src": "USGS", "time": float(p["time"]) / 1000.0,
                    "mag": _num(p.get("mag"), float("nan")), "magtype": str(p.get("magType") or ""),
                    "depth_km": _num(c[2] if len(c) > 2 else None, float("nan")),
                    "lat": float(c[1]), "lon": float(c[0]),
                    "region": str(p.get("place") or "").strip(),
                    "url": str(p.get("url") or ""), "tsunami": bool(p.get("tsunami")),
                    "felt": int(p["felt"]) if p.get("felt") else None,
                    "alert": p.get("alert") or None})
    return out


def _nan(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def merge_quakes(*lists: list) -> list:
    """One entry per earthquake, newest first. Two reports are the same quake
    when they are within 60 s and 120 km of each other."""
    merged: list = []
    for q in sorted((q for lst in lists for q in lst), key=lambda q: q["time"]):
        same = None
        for o in reversed(merged):
            if q["time"] - o["time"] > 60:
                break
            if distance_km(o["lat"], o["lon"], q["lat"], q["lon"]) <= 120:
                same = o
                break
        if same is None:
            merged.append(dict(q, sources=list(q.get("sources") or [q["src"]]),
                               ids=list(q.get("ids") or [q["id"]])))
            continue
        keep_new = (q["src"] == "EMSC") == _in_euromed(q["lat"], q["lon"])
        main, other = (q, same) if keep_new else (same, q)
        combined = dict(main, sources=sorted(set(same["sources"]) | set(q.get("sources") or [q["src"]])),
                        ids=same["ids"] + list(q.get("ids") or [q["id"]]))
        combined["tsunami"] = bool(main.get("tsunami") or other.get("tsunami"))
        combined["felt"] = main.get("felt") or other.get("felt")
        combined["alert"] = main.get("alert") or other.get("alert")
        if _nan(combined["mag"]) and not _nan(other["mag"]):
            combined["mag"], combined["magtype"] = other["mag"], other["magtype"]
        merged[merged.index(same)] = combined
    for q in merged:
        q["mag"] = None if _nan(q["mag"]) else round(q["mag"], 1)
        q["depth_km"] = None if _nan(q["depth_km"]) else q["depth_km"]
    merged.sort(key=lambda q: -q["time"])
    return merged


def fetch_quakes(lat: Optional[float], lon: Optional[float], radius_km: Optional[float],
                 min_mag: float, since: float) -> tuple[Optional[list], list, str]:
    """(quakes newest first, sources that answered, problem). None only when
    neither service answered."""
    jobs = {"EMSC": _q_emsc, "USGS": _q_usgs}
    results, problems = {}, []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {name: pool.submit(fn, since, min_mag, lat, lon, radius_km)
                   for name, fn in jobs.items()}
        for name, fut in futures.items():
            try:
                results[name] = fut.result()
            except Exception as exc:
                problems.append(f"{name}: {type(exc).__name__}")
    if not results:
        return None, [], "; ".join(problems)
    quakes = merge_quakes(*results.values())
    if lat is not None and radius_km:
        quakes = [q for q in quakes if distance_km(lat, lon, q["lat"], q["lon"]) <= radius_km * 1.01]
    quakes = [q for q in quakes if q["mag"] is None or q["mag"] >= min_mag - 1e-6]
    return quakes, sorted(results), "; ".join(problems)


_quake_memo = _Memo(ttl=120)


def quakes_for_view(lat: float, lon: float, span: float) -> Optional[list]:
    """What a view shows: the world's strong quakes of the last day from space,
    every quake of the last week close up."""
    if span >= MAP_SPAN:
        key = ("world",)

        def fetch():
            return fetch_quakes(None, None, None, _WORLD_MIN_MAG, time.time() - 86400)[0]
    else:
        radius = min(5000.0, span * 1.9)
        min_mag = 2.5 if span > 30 else 1.5
        key = (round(lat, 1), round(lon, 1), round(radius, -1), min_mag)

        def fetch():
            return fetch_quakes(lat, lon, radius, min_mag, time.time() - 7 * 86400)[0]
    return _quake_memo.get(key, fetch)


def _quake_facts(q: dict, units: str, home: Optional[dict], of: str = "user") -> dict:
    """`home` is the point distances are measured from; `of` says whose it is
    ("user", or "place" when the user asked about somewhere else)."""
    facts = {
        "magnitude": f"{q['mag']:.1f} {q['magtype']}".strip() if q["mag"] is not None else None,
        "where": q["region"] or None,
        "depth": fmt_km(q["depth_km"], units) if q["depth_km"] is not None else None,
        "time": _iso(q["time"]),
        "ago": fmt_ago(time.time() - q["time"]),
        "tsunami_flag": True if q.get("tsunami") else None,
        "felt_reports": q.get("felt"),
        "impact_alert": q.get("alert"),
    }
    if home:
        d = distance_km(home["lat"], home["lon"], q["lat"], q["lon"])
        b = bearing_deg(home["lat"], home["lon"], q["lat"], q["lon"])
        facts[f"distance_from_{of}"] = fmt_km(d, units)
        facts[f"direction_from_{of}"] = f"{compass(b)} ({b:.0f} deg)"
    return facts


def _quake_line(q: dict, units: str, home: Optional[dict]) -> str:
    mag = f"M{q['mag']:.1f}" if q["mag"] is not None else "M?"
    where = ""
    if home:
        d = distance_km(home["lat"], home["lon"], q["lat"], q["lon"])
        where = f"{fmt_km(d, units)} {arrow(bearing_deg(home['lat'], home['lon'], q['lat'], q['lon']))} · "
    depth = f"↓ {fmt_km(q['depth_km'], units)} · " if q["depth_km"] is not None else ""
    flag = "  ≈" if q.get("tsunami") else ""
    return (f"◉ {mag}  {q['region']}{flag}\n"
            f"    {where}{depth}{_hm(q['time'])} ({fmt_ago(time.time() - q['time'])})")


def _quake_layer(quakes: list) -> list:
    now = time.time()
    return [{"lat": q["lat"], "lon": q["lon"], "mag": q["mag"] or 0.0,
             "age_s": now - q["time"], "ref": q} for q in quakes]


# ─────────────────────────────────────────────────────────────────────────────
# Disasters — GDACS (official alert levels) + NASA EONET
# ─────────────────────────────────────────────────────────────────────────────

_GDACS_KIND = {"TC": "cyclone", "VO": "volcano", "WF": "wildfire", "FL": "flood", "DR": "drought"}
_EONET_KIND = {"wildfires": "wildfire", "volcanoes": "volcano", "severeStorms": "storm",
               "seaLakeIce": "ice", "floods": "flood"}
_LEVEL_RANK = {"red": 3, "orange": 2, "green": 1, "": 0}


def _fetch_events() -> list:
    """Current disasters, one entry each. GDACS's reading is kept where both
    list the same thing, because it carries the official alert level."""
    answers, problems = {}, []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {"GDACS": pool.submit(_get_json, _GDACS, 25), "EONET": pool.submit(_get_json, _EONET, 25)}
        for name, fut in futures.items():
            try:
                answers[name] = fut.result()
            except Exception as exc:
                problems.append(f"{name}: {type(exc).__name__}")
    if not answers:
        raise RuntimeError("; ".join(problems))
    events: list = []
    for f in (answers.get("GDACS") or {}).get("features") or []:
        p = f.get("properties") or {}
        kind = _GDACS_KIND.get(str(p.get("eventtype") or ""))
        coords = (f.get("geometry") or {}).get("coordinates") or []
        if not kind or len(coords) < 2 or p.get("iscurrent") in (False, "false"):
            continue
        url = p.get("url")
        events.append({"id": f"gdacs:{p.get('eventtype')}{p.get('eventid')}", "kind": kind,
                       "level": str(p.get("alertlevel") or "").lower(),
                       "lat": float(coords[1]), "lon": float(coords[0]),
                       "name": str(p.get("name") or p.get("eventname") or "").strip(),
                       "country": str(p.get("country") or "").strip(),
                       "since": _parse_utc(p.get("fromdate")),
                       "severity": re.sub(r"^Magnitude 0\s*$", "",
                                          str((p.get("severitydata") or {}).get("severitytext") or "").strip()),
                       "source": "GDACS",
                       "url": (url.get("report") if isinstance(url, dict) else str(url or ""))})
    for ev in (answers.get("EONET") or {}).get("events") or []:
        cats = [c.get("id") for c in ev.get("categories") or []]
        kind = next((_EONET_KIND[c] for c in cats if c in _EONET_KIND), None)
        geo = (ev.get("geometry") or [])[-1:]
        if not kind or not geo:
            continue
        g = geo[0]
        coords = g.get("coordinates") or []
        if g.get("type") == "Polygon" and coords:
            ring = coords[0]
            coords = [sum(c[0] for c in ring) / len(ring), sum(c[1] for c in ring) / len(ring)]
        if len(coords) < 2:
            continue
        lat, lon = float(coords[1]), float(coords[0])
        if any(e["kind"] == kind and distance_km(e["lat"], e["lon"], lat, lon) < 60 for e in events):
            continue
        mag = g.get("magnitudeValue")
        events.append({"id": f"eonet:{ev.get('id')}", "kind": kind, "level": "", "lat": lat, "lon": lon,
                       "name": str(ev.get("title") or "").strip(), "country": "",
                       "since": _parse_utc(g.get("date")),
                       "severity": (f"{mag:g} {g.get('magnitudeUnit') or ''}".strip() if mag else ""),
                       "source": "NASA EONET",
                       "url": str(((ev.get("sources") or [{}])[0]).get("url") or "")})
    for e in events:
        e["rank"] = _LEVEL_RANK.get(e["level"], 0) * 10 + (3 if e["kind"] in ("cyclone", "volcano") else 1)
    return events


_events_feed = _Feed("disasters", _fetch_events, ttl=15 * 60)


def _event_label(e: dict) -> str:
    name = e["name"]
    for prefix in ("Tropical Cyclone ", "Eruption ", "Flood in ", "Drought in ", "Forest fires in "):
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name.strip()[:28]


def _event_layer(events: list, span: float) -> list:
    """From space every small wildfire would be noise — only those GDACS rates
    orange or red are drawn there; close up, all of them."""
    out = []
    for e in events:
        if span >= MAP_SPAN and e["kind"] == "wildfire" and _LEVEL_RANK.get(e["level"], 0) < 2:
            continue
        out.append(dict(e, label=_event_label(e) if e["rank"] >= 13 or span < MAP_SPAN else ""))
    return out


def _event_facts(e: dict, units: str, ref: Optional[dict], of: str = "user") -> dict:
    facts = {"type": e["kind"], "name": e["name"] or None, "alert_level": e["level"] or None,
             "country": e["country"] or None, "severity": e["severity"] or None,
             "since": _iso(e["since"]) if e.get("since") else None, "source": e["source"]}
    if ref:
        d = distance_km(ref["lat"], ref["lon"], e["lat"], e["lon"])
        b = bearing_deg(ref["lat"], ref["lon"], e["lat"], e["lon"])
        facts[f"distance_from_{of}"] = fmt_km(d, units)
        facts[f"direction_from_{of}"] = f"{compass(b)} ({b:.0f} deg)"
    return facts


_EVENT_GLYPH = {"cyclone": "◎", "storm": "◎", "volcano": "▲", "wildfire": "◆", "flood": "≈",
                "drought": "■", "ice": "◇"}


def _event_line(e: dict, units: str, ref: Optional[dict]) -> str:
    level = {"red": "  ●●●", "orange": "  ●●", "green": "  ●"}.get(e["level"], "")
    parts = []
    if ref:
        d = distance_km(ref["lat"], ref["lon"], e["lat"], e["lon"])
        parts.append(f"{fmt_km(d, units)} {arrow(bearing_deg(ref['lat'], ref['lon'], e['lat'], e['lon']))}")
    parts += [x for x in (e["country"], e["severity"]) if x]
    return f"{_EVENT_GLYPH.get(e['kind'], '■')} {e['name']}{level}\n    " + " · ".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Aircraft, weather, aurora
# ─────────────────────────────────────────────────────────────────────────────

_air_memo = _Memo(ttl=15, size=16)


def fetch_aircraft(lat: float, lon: float, radius_km: float) -> Optional[list]:
    """Live ADS-B positions around a point (community network, no key)."""
    nm = max(1, min(250, math.ceil(radius_km / 1.852)))

    def fetch():
        try:
            data = _get_json(_ADSB.format(lat=lat, lon=lon, nm=nm), timeout=8)
        except Exception as exc:
            _print(f"aircraft not fetched: {type(exc).__name__}")
            return None
        out = []
        for a in (data or {}).get("ac") or []:
            try:
                alat, alon = float(a["lat"]), float(a["lon"])
            except (KeyError, TypeError, ValueError):
                continue
            if _num(a.get("seen_pos", a.get("seen")), 0) > 60:
                continue
            alt = a.get("alt_baro")
            out.append({"lat": alat, "lon": alon, "track": _num(a.get("track"), 0.0),
                        "speed_ms": _num(a.get("gs"), 0.0) * 0.514444,
                        "t0": time.time() - _num(a.get("seen_pos", a.get("seen")), 0.0),
                        "on_ground": alt == "ground",
                        "alt_m": None if alt in (None, "ground") else _num(alt, 0) * 0.3048,
                        "military": bool(int(_num(a.get("dbFlags"), 0)) & 1),
                        "label": str(a.get("flight") or "").strip() or str(a.get("r") or "").strip(),
                        "type": str(a.get("t") or "").strip()})
        return out
    return _air_memo.get((round(lat, 2), round(lon, 2), nm), fetch)


_wx_memo = _Memo(ttl=600, size=64)
_WMO = [((0,), "☀", "clear"), ((1,), "☀", "mainly clear"), ((2,), "◐", "partly cloudy"),
        ((3,), "☁", "overcast"), ((45, 48), "≡", "fog"), ((51, 53, 55, 56, 57), "☂", "drizzle"),
        ((61, 63, 65, 66, 67, 80, 81, 82), "☂", "rain"), ((71, 73, 75, 77, 85, 86), "❄", "snow"),
        ((95, 96, 99), "⚡", "thunderstorm")]


# MET Norway's symbol words (the app's own weather source, core/cloud) as the
# card's symbol and words - the same order of checks as _WMO above.
_MET_WORDS = [("thunder", "⚡", "thunderstorm"), ("snow", "❄", "snow"), ("sleet", "❄", "snow"),
              ("rain", "☂", "rain"), ("fog", "≡", "fog"), ("partlycloudy", "◐", "partly cloudy"),
              ("cloudy", "☁", "overcast"), ("fair", "☀", "mainly clear"), ("clearsky", "☀", "clear")]


def _sun_times(lat: float, lon: float, zone) -> tuple[str, str]:
    """Today's sunrise and sunset at a place, on its own clock ("HH:MM"),
    worked out here from the Sun's position (NOAA's formulas) - no service.
    "—" for both in polar day or night."""
    import math
    local = datetime.now(zone)
    n = local.timetuple().tm_yday
    g = 2 * math.pi / 365.0 * (n - 1)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    phi = math.radians(lat)
    cos_h = (math.cos(math.radians(90.833)) / (math.cos(phi) * math.cos(decl))
             - math.tan(phi) * math.tan(decl))
    if not -1.0 <= cos_h <= 1.0:
        return "—", "—"
    ha = math.degrees(math.acos(cos_h))
    midnight = datetime(local.year, local.month, local.day, tzinfo=timezone.utc)
    out = []
    for minutes in (720 - 4 * (lon + ha) - eqt, 720 - 4 * (lon - ha) - eqt):
        out.append((midnight + timedelta(minutes=minutes)).astimezone(zone).strftime("%H:%M"))
    return out[0], out[1]


def _weather_met(lat: float, lon: float) -> Optional[dict]:
    """The card from MET Norway through the app's own weather code
    (core/cloud: cached per point, its terms followed). None where that code is
    not there (an older app): Open-Meteo then (_weather_open_meteo)."""
    try:
        from core import cloud
        data = cloud._forecast(lat, lon)
        zone = cloud.place_zone(lat, lon)
    except (ImportError, AttributeError):
        return None
    series = (data.get("properties") or {}).get("timeseries") or []
    if not series:
        return None
    if zone is None:
        zone = timezone(timedelta(hours=round(lon / 15.0)))
    first = series[0].get("data") or {}
    inst = (first.get("instant") or {}).get("details") or {}
    if inst.get("air_temperature") is None:
        return None
    block = first.get("next_1_hours") or first.get("next_6_hours") or {}
    code = str((block.get("summary") or {}).get("symbol_code") or "")
    symbol, words = next(((sym, w) for key, sym, w in _MET_WORDS if key in code), ("·", "unknown"))
    t = float(inst["air_temperature"])
    wind = float(inst.get("wind_speed") or 0) * 3.6
    rh = float(inst.get("relative_humidity") or 0)
    # MET gives no "feels like": the wind chill below 10 °C, else the air itself.
    feels = (13.12 + 0.6215 * t - 11.37 * wind ** 0.16 + 0.3965 * t * wind ** 0.16
             if t <= 10 and wind > 4.8 else t)
    sunrise, sunset = _sun_times(lat, lon, zone)
    offset = datetime.now(zone).utcoffset()
    return {"temp": t, "feels": round(feels, 1), "humidity": rh, "wind_kmh": wind,
            "wind_from": float(inst.get("wind_from_direction") or 0),
            "symbol": symbol, "sky": words, "is_day": not code.endswith("_night"),
            "offset_s": offset.total_seconds() if offset else 0,
            "tz": str(getattr(zone, "key", "") or ""), "sunrise": sunrise, "sunset": sunset,
            "source": "MET Norway"}


def weather(lat: float, lon: float) -> Optional[dict]:
    """Now, today's sunrise and sunset, and the place's own clock: MET Norway
    (CC BY 4.0 - allowed in a paid product) through the app's weather code;
    Open-Meteo only in an app without it (its free API is non-commercial)."""
    def fetch():
        try:
            met = _weather_met(lat, lon)
        except Exception as exc:
            _print(f"weather not fetched: {type(exc).__name__}")
            return None
        if met is not None:
            return met
        return _weather_open_meteo(lat, lon)
    return _wx_memo.get((round(lat, 2), round(lon, 2)), fetch)


def _weather_open_meteo(lat: float, lon: float) -> Optional[dict]:
    """The card from Open-Meteo: for an app without core/cloud's weather
    (its free API is for non-commercial use)."""
    params = {"latitude": f"{lat:.3f}", "longitude": f"{lon:.3f}",
              "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                         "wind_speed_10m,wind_direction_10m,weather_code,is_day",
              "daily": "sunrise,sunset", "timezone": "auto", "forecast_days": 1}
    try:
        d = _get_json(_METEO + "?" + urllib.parse.urlencode(params), timeout=8)
    except Exception as exc:
        _print(f"weather not fetched: {type(exc).__name__}")
        return None
    cur = (d or {}).get("current") or {}
    if "temperature_2m" not in cur:
        return None
    code = int(_num(cur.get("weather_code"), -1))
    symbol, words = next(((s, w) for codes, s, w in _WMO if code in codes), ("·", "unknown"))
    daily = d.get("daily") or {}
    return {"temp": _num(cur.get("temperature_2m"), 0), "feels": _num(cur.get("apparent_temperature"), 0),
            "humidity": _num(cur.get("relative_humidity_2m"), 0),
            "wind_kmh": _num(cur.get("wind_speed_10m"), 0),
            "wind_from": _num(cur.get("wind_direction_10m"), 0),
            "symbol": symbol, "sky": words, "is_day": bool(cur.get("is_day")),
            "offset_s": _num(d.get("utc_offset_seconds"), 0), "tz": d.get("timezone") or "",
            "sunrise": ((daily.get("sunrise") or [""])[0] or "")[-5:],
            "sunset": ((daily.get("sunset") or [""])[0] or "")[-5:], "source": "Open-Meteo"}


def _place_time(offset_s: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=offset_s)).strftime("%H:%M")


def _weather_card(label: str, wx: dict, units: str) -> list:
    return [("big", "#eaf6ff", label[:34]),
            ("mid", None, f"{_place_time(wx['offset_s'])}   {_offset_text(wx['offset_s'])}"),
            ("mid", "#eaf6ff", f"{wx['symbol']}  {fmt_temp(wx['temp'], units)}   "
                               f"≈ {fmt_temp(wx['feels'], units)}"),
            ("small", None, f"{wx['humidity']:.0f} %   ·   {fmt_speed(wx['wind_kmh'], units)} "
                            f"{arrow(wx['wind_from'] + 180)}"),
            ("small", None, f"☀ ↑ {wx['sunrise']}      ☀ ↓ {wx['sunset']}")]


def _weather_facts(wx: dict, units: str) -> dict:
    return {"local_time": f"{_place_time(wx['offset_s'])} ({_offset_text(wx['offset_s'])}, {wx['tz']})",
            "weather": wx["sky"], "temperature": fmt_temp(wx["temp"], units),
            "feels_like": fmt_temp(wx["feels"], units), "humidity": f"{wx['humidity']:.0f} %",
            "wind": f"{fmt_speed(wx['wind_kmh'], units)} from {compass(wx['wind_from'])}",
            "sunrise_local": wx["sunrise"], "sunset_local": wx["sunset"]}


def _fetch_aurora() -> dict:
    data = _get_json(_OVATION, timeout=20)
    grid = np.zeros((181, 360), np.float32)
    for lon, lat, value in data.get("coordinates") or []:
        grid[int(lat) + 90, int(lon) % 360] = float(value)
    return {"grid": grid, "time": data.get("Forecast Time") or data.get("Observation Time") or ""}


def _fetch_kp() -> dict:
    now = _get_json(_KP, timeout=10)
    try:
        forecast = _get_json(_KP_FORECAST, timeout=10)
    except Exception:
        forecast = None

    def row_value(row):
        if isinstance(row, dict):
            return _num(row.get("Kp", row.get("kp")), float("nan"))
        return _num(row[1], float("nan"))

    def row_time(row):
        return _parse_utc(row.get("time_tag") if isinstance(row, dict) else row[0])
    upcoming = [row_value(r) for r in (forecast or []) if isinstance(r, (dict, list))
                if (lambda t: t is not None and time.time() <= t <= time.time() + 36 * 3600)(row_time(r))]
    return {"kp": row_value(now[-1]) if now else None,
            "max_next_36h": max((v for v in upcoming if not math.isnan(v)), default=None)}


_aurora_feed = _Feed("aurora", _fetch_aurora, ttl=10 * 60)
_kp_feed = _Feed("kp", _fetch_kp, ttl=15 * 60)


def _aurora_layer() -> Optional[np.ndarray]:
    got = _aurora_feed.get(0.0)
    if not got:
        return None
    # probability (%) → glow: faint from 5 %, full from 50 %
    return np.clip((got["grid"] - 4.0) / 46.0, 0.0, 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# The ISS — orbit, Sun, passes
# ─────────────────────────────────────────────────────────────────────────────

_A_KM = 6378.137
_F = 1 / 298.257223563
_E2 = _F * (2 - _F)
_tle_lock = threading.Lock()
_tle_mem: dict = {}
_sat_cache: dict = {}


def _tle_epoch(line1: str) -> Optional[float]:
    try:
        yy = int(line1[18:20])
        day = float(line1[20:32])
    except ValueError:
        return None
    year = 2000 + yy if yy < 57 else 1900 + yy
    return calendar.timegm((year, 1, 1, 0, 0, 0, 0, 0, 0)) + (day - 1) * 86400


def _tle() -> Optional[dict]:
    """{"l1", "l2", "epoch", "source"}. Twelve hours in the cache; an old one is
    still better than none when both sources are down."""
    mem = _tle_mem.get("tle")
    if mem and time.time() - mem.get("fetched", 0) < _TLE_TTL:
        return mem
    with _tle_lock:
        with _cache_lock:
            cached = _load_cache().get("tle")
        if cached and time.time() - cached.get("fetched", 0) < _TLE_TTL:
            _tle_mem["tle"] = cached
            return cached
        for name, url in _TLE_SOURCES:
            try:
                raw = _get(url, timeout=15).decode("utf-8", "replace")
                if raw.lstrip().startswith("{"):
                    data = json.loads(raw)
                    l1, l2 = data.get("line1", ""), data.get("line2", "")
                else:
                    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
                    l1 = next((ln for ln in lines if ln.startswith(f"1 {_ISS_ID}")), "")
                    l2 = next((ln for ln in lines if ln.startswith(f"2 {_ISS_ID}")), "")
                if not (l1.startswith(f"1 {_ISS_ID}") and l2.startswith(f"2 {_ISS_ID}")):
                    raise ValueError("not an ISS element set")
            except Exception as exc:
                _print(f"orbit elements not fetched from {name}: {type(exc).__name__}")
                continue
            tle = {"l1": l1, "l2": l2, "epoch": _tle_epoch(l1), "source": name,
                   "fetched": time.time()}
            with _cache_lock:
                cache = _load_cache()
                cache["tle"] = tle
                _save_cache(cache)
            _tle_mem["tle"] = tle
            return tle
        return cached


def _satrec(tle: dict):
    from sgp4.api import Satrec
    key = tle["l1"]
    if key not in _sat_cache:
        _sat_cache.clear()
        _sat_cache[key] = Satrec.twoline2rv(tle["l1"], tle["l2"])
    return _sat_cache[key]


def _jd(ts: np.ndarray) -> np.ndarray:
    return ts / 86400.0 + 2440587.5


def _gmst(jd: np.ndarray) -> np.ndarray:
    t = (jd - 2451545.0) / 36525.0
    g = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + t * t * (0.000387933 - t / 38710000.0)
    return np.radians(np.mod(g, 360.0))


def _sun_eci(jd: np.ndarray) -> np.ndarray:
    """Unit vector to the Sun, low-precision almanac formula (~0.01°)."""
    n = jd - 2451545.0
    L = np.radians(np.mod(280.460 + 0.9856474 * n, 360.0))
    g = np.radians(np.mod(357.528 + 0.9856003 * n, 360.0))
    lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
    eps = np.radians(23.439 - 0.0000004 * n)
    return np.stack([np.cos(lam), np.cos(eps) * np.sin(lam), np.sin(eps) * np.sin(lam)], axis=-1)


def _to_ecef(v: np.ndarray, gmst: np.ndarray) -> np.ndarray:
    c, s = np.cos(gmst), np.sin(gmst)
    return np.stack([v[..., 0] * c + v[..., 1] * s, -v[..., 0] * s + v[..., 1] * c, v[..., 2]], axis=-1)


def _geodetic(r: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """ECEF km → (lat°, lon°, altitude km), WGS-84."""
    x, y, z = r[..., 0], r[..., 1], r[..., 2]
    lon = np.arctan2(y, x)
    p = np.hypot(x, y)
    lat = np.arctan2(z, p * (1 - _E2))
    for _ in range(3):
        n = _A_KM / np.sqrt(1 - _E2 * np.sin(lat) ** 2)
        lat = np.arctan2(z + _E2 * n * np.sin(lat), p)
    n = _A_KM / np.sqrt(1 - _E2 * np.sin(lat) ** 2)
    alt = p / np.maximum(np.cos(lat), 1e-9) - n
    return np.degrees(lat), np.degrees(lon), alt


def _observer(lat: float, lon: float) -> np.ndarray:
    p, l = math.radians(lat), math.radians(lon)
    n = _A_KM / math.sqrt(1 - _E2 * math.sin(p) ** 2)
    return np.array([n * math.cos(p) * math.cos(l), n * math.cos(p) * math.sin(l),
                     n * (1 - _E2) * math.sin(p)])


def _enu(d: np.ndarray, lat: float, lon: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    p, l = math.radians(lat), math.radians(lon)
    dx, dy, dz = d[..., 0], d[..., 1], d[..., 2]
    e = -math.sin(l) * dx + math.cos(l) * dy
    n = -math.sin(p) * math.cos(l) * dx - math.sin(p) * math.sin(l) * dy + math.cos(p) * dz
    u = math.cos(p) * math.cos(l) * dx + math.cos(p) * math.sin(l) * dy + math.sin(p) * dz
    return e, n, u


def _propagate(ts: np.ndarray) -> Optional[dict]:
    """Positions for many moments: TEME and ECEF (km), the Sun, sunlit flags."""
    tle = _tle()
    if not tle or not _sgp4_ok():
        return None
    sat = _satrec(tle)
    ts = np.asarray(ts, dtype=np.float64)
    jd = _jd(ts)
    jd_i = np.floor(jd - 0.5) + 0.5
    err, r, v = sat.sgp4_array(jd_i, jd - jd_i)
    gm = _gmst(jd)
    sun = _sun_eci(jd)
    proj = np.sum(r * sun, axis=-1)
    perp = np.linalg.norm(r - proj[:, None] * sun, axis=-1)
    return {"ts": ts, "ok": err == 0, "r": r, "v": v, "ecef": _to_ecef(r, gm),
            "sun_ecef": _to_ecef(sun, gm), "lit": (proj > 0) | (perp > _A_KM), "tle": tle}


def subsolar(ts: float) -> tuple[float, float]:
    jd = _jd(np.array([ts]))
    s = _to_ecef(_sun_eci(jd), _gmst(jd))[0]
    return math.degrees(math.asin(s[2])), math.degrees(math.atan2(s[1], s[0]))


def sun_elevation(lat: float, lon: float, ts: float) -> float:
    jd = _jd(np.array([ts]))
    s = _to_ecef(_sun_eci(jd), _gmst(jd))
    return float(np.degrees(np.arcsin(np.clip(_enu(s, lat, lon)[2], -1, 1)))[0])


def _slerp_track(points: list, per_segment: int = 12) -> list:
    """Coarse subpoints → a smooth curve along great circles between them."""
    out = []
    for a, b in zip(points, points[1:]):
        out.extend(view.great_circle(a, b, per_segment)[:-1])
    if points:
        out.append(points[-1])
    return out


def iss_state(ts: Optional[float] = None, tracks: bool = False) -> Optional[dict]:
    """Where the ISS is. From the orbit model when sgp4 is installed, otherwise
    from wheretheiss.at — the answer has the same shape either way."""
    ts = time.time() if ts is None else ts
    prop = _propagate(np.array([ts]))
    if prop is not None and prop["ok"][0]:
        lat, lon, alt = (float(a[0]) for a in _geodetic(prop["ecef"]))
        speed = float(np.linalg.norm(prop["v"][0])) * 3600
        state = {"lat": lat, "lon": lon, "alt_km": alt, "speed_kmh": speed,
                 "sunlit": bool(prop["lit"][0]), "source": "orbit model",
                 "tle_age_h": (ts - (prop["tle"].get("epoch") or ts)) / 3600}
        if tracks:
            for key, arr in (("track_past", np.arange(ts - 45 * 60, ts + 1, 60.0)),
                             ("track_next", np.arange(ts, ts + 95 * 60 + 1, 60.0))):
                pr = _propagate(arr)
                la, lo, _ = _geodetic(pr["ecef"])
                state[key] = [(float(a), float(b)) for a, b, ok in zip(la, lo, pr["ok"]) if ok]
    else:
        try:
            data = _get_json(_WTIA + "?units=kilometers", timeout=10)
            state = {"lat": float(data["latitude"]), "lon": float(data["longitude"]),
                     "alt_km": float(data["altitude"]), "speed_kmh": float(data["velocity"]),
                     "sunlit": data.get("visibility") == "daylight", "source": "wheretheiss.at"}
        except Exception as exc:
            _print(f"ISS position not fetched: {type(exc).__name__}")
            return None
        if tracks:
            try:
                past = [ts - 45 * 60 + i * 5 * 60 for i in range(10)]
                nxt = [ts + i * 95 * 60 / 9 for i in range(10)]
                for key, stamps in (("track_past", past), ("track_next", nxt)):
                    rows = _get_json(f"{_WTIA}/positions?timestamps="
                                     + ",".join(str(int(s)) for s in stamps), timeout=10)
                    pts = [(float(r["latitude"]), float(r["longitude"])) for r in rows or []]
                    state[key] = _slerp_track(pts)
            except Exception as exc:
                _print(f"ISS track not fetched: {type(exc).__name__}")
    h = max(200.0, state["alt_km"])
    state["footprint_m"] = _EARTH_KM * math.acos(_EARTH_KM / (_EARTH_KM + h)) * 1000
    return state


def _iss_card(state: dict, units: str) -> list:
    return [("big", "#eaf6ff", "ISS"),
            ("mid", None, f"{fmt_km(state['alt_km'], units)} ↑"),
            ("small", None, fmt_speed(state["speed_kmh"], units)),
            ("small", None, f"{state['lat']:.2f}, {state['lon']:.2f}"),
            ("small", None, "☀" if state.get("sunlit") else "◐")]


def _magnitude(rng_km: float, phase: float) -> float:
    """Approximate visual magnitude: the ISS's standard magnitude (−1.8 at
    1000 km, half lit) scaled by distance and by how much of its lit side faces
    the observer (a diffuse sphere)."""
    f = (math.sin(phase) + (math.pi - phase) * math.cos(phase)) / math.pi
    return -1.8 + 5 * math.log10(max(rng_km, 1.0) / 1000.0) - 2.5 * math.log10(max(f, 1e-4) * math.pi)


def iss_passes(lat: float, lon: float, days: float = 3.0, min_el: float = 10.0,
               visible_only: bool = True, limit: int = 8, start: Optional[float] = None) -> list:
    """Passes over (lat, lon). A pass is VISIBLE when, at the same moment, the
    ISS is above `min_el`, lit by the Sun, and the sky at the observer is dark
    (Sun more than 6° below the horizon). Times are found to the second."""
    start = time.time() if start is None else start
    obs = _observer(lat, lon)
    coarse = start + np.arange(0.0, days * 86400.0, 20.0)
    pr = _propagate(coarse)
    if pr is None:
        return []
    e0, n0, u0 = _enu(pr["ecef"] - obs, lat, lon)
    above = (np.degrees(np.arctan2(u0, np.hypot(e0, n0))) > 0) & pr["ok"]
    passes: list = []
    i, n = 0, len(coarse)
    while i < n and len(passes) < limit:
        if not above[i]:
            i += 1
            continue
        j = i
        while j < n and above[j]:
            j += 1
        fine_ts = np.arange(coarse[max(0, i - 1)], coarse[min(n - 1, j)] + 1.0, 1.0)
        i = j
        fp = _propagate(fine_ts)
        d = fp["ecef"] - obs
        e_, n_, u_ = _enu(d, lat, lon)
        fel = np.degrees(np.arctan2(u_, np.hypot(e_, n_)))
        faz = np.mod(np.degrees(np.arctan2(e_, n_)), 360.0)
        rng = np.linalg.norm(d, axis=-1)
        sun_el = np.degrees(np.arcsin(np.clip(_enu(fp["sun_ecef"], lat, lon)[2], -1, 1)))
        up = (fel > 0) & fp["ok"]
        if not up.any():
            continue
        peak = int(np.argmax(np.where(up, fel, -90)))
        if fel[peak] < min_el:
            continue
        vis = up & fp["lit"] & (sun_el < -6.0) & (fel >= min_el)
        if visible_only and not vis.any():
            continue
        window = vis if vis.any() else (up & (fel >= min_el))
        idx = np.flatnonzero(window)
        a, b = int(idx[0]), int(idx[-1])
        top = a + int(np.argmax(fel[a:b + 1]))
        to_obs = -d[top] / rng[top]
        phase = math.acos(max(-1.0, min(1.0, float(fp["sun_ecef"][top] @ to_obs))))
        track = [(float(faz[k]), float(fel[k]), bool(vis[k]))
                 for k in range(0, len(fine_ts), 5) if up[k]]
        passes.append({
            "visible": bool(vis.any()),
            "rise": float(fine_ts[np.flatnonzero(up)[0]]), "set": float(fine_ts[np.flatnonzero(up)[-1]]),
            "start": float(fine_ts[a]), "start_az": float(faz[a]), "start_el": float(fel[a]),
            "peak": float(fine_ts[top]), "peak_az": float(faz[top]), "peak_el": float(fel[top]),
            "end": float(fine_ts[b]), "end_az": float(faz[b]), "end_el": float(fel[b]),
            "seconds": float(fine_ts[b] - fine_ts[a]),
            "magnitude": round(_magnitude(float(rng[top]), phase), 1) if vis.any() else None,
            "track": track,
        })
    return passes


def _pass_facts(p: dict) -> dict:
    return {
        "date": _local(p["start"]).strftime("%Y-%m-%d"),
        "appears": f"{_hm(p['start'])} low in the {compass(p['start_az'])} "
                   f"({p['start_az']:.0f} deg, {p['start_el']:.0f} deg up)",
        "highest": f"{_hm(p['peak'])} in the {compass(p['peak_az'])}, {p['peak_el']:.0f} deg up",
        "disappears": f"{_hm(p['end'])} in the {compass(p['end_az'])} "
                      f"({p['end_az']:.0f} deg, {p['end_el']:.0f} deg up)",
        "visible_for": f"{max(1, round(p['seconds'] / 60))} min",
        "brightness_magnitude_approx": p["magnitude"],
        "naked_eye_visible": p["visible"],
        "starts_in": fmt_ago(p["start"] - time.time()) if p["start"] > time.time() else "now",
    }


def _pass_line(p: dict) -> str:
    star = f"  ★ {p['magnitude']:+.1f}" if p["magnitude"] is not None else "  ○"
    return (f"✦ {_local(p['start']):%Y-%m-%d}   {_hm(p['start'])} → {_hm(p['end'])}{star}\n"
            f"    {arrow(p['start_az'])} {p['start_az']:.0f}°  ·  ▲ {p['peak_el']:.0f}° "
            f"{arrow(p['peak_az'])}  ·  {arrow(p['end_az'])} {p['end_az']:.0f}°")


def _draw_sky(p: dict) -> Optional[str]:
    marks = [(p["start_az"], p["start_el"], _hm(p["start"])),
             (p["peak_az"], p["peak_el"], f"{_hm(p['peak'])} · {p['peak_el']:.0f}°"),
             (p["end_az"], p["end_el"], _hm(p["end"]))]
    brightness = f"★ {p['magnitude']:+.1f}".replace("-", "−") if p["magnitude"] is not None else ""
    return view.render_sky(_out("sky"), track=p["track"], marks=marks, accent=_accent(),
                           stamp_date=f"{_local(p['start']):%Y-%m-%d}", brightness=brightness)


def _country_below(lat: float, lon: float) -> Optional[str]:
    try:
        data = _nominatim("reverse", {"lat": f"{lat:.3f}", "lon": f"{lon:.3f}",
                                      "format": "jsonv2", "zoom": 3})
    except Exception:
        return None
    if not isinstance(data, dict) or data.get("error"):
        return None                                        # open water
    return ((data.get("address") or {}).get("country") or data.get("name") or None)


# ─────────────────────────────────────────────────────────────────────────────
# Every satellite in orbit
# ─────────────────────────────────────────────────────────────────────────────
#
# CelesTrak's catalogue of active objects (~17 000, one 7 MB request taking
# ~17 s) kept on disk. CelesTrak refuses a download of data that has not
# changed since the last one (HTTP 403, measured 2026-11-01), so it is asked
# at most every few hours and a refusal keeps the copy already here. With
# nothing kept yet and CelesTrak refusing, SatNOGS' smaller list (~1 700) is
# used. Positions come from the same orbit model as the ISS, all at once
# (17 000 objects in ~10 ms).

_SATS_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=json"
_SATNOGS_URL = "https://db.satnogs.org/api/tle/?format=json"
_SATS_FILE = OUT_DIR / "satellites.json"
_SATS_FRESH = 6 * 3600
_SATS_RETRY = 3 * 3600
# Orbit regimes by period and shape — the usual classes, read from the elements
REGIMES = ("LEO", "MEO", "GEO", "HEO")
# A constellation is a family with more members than a satellite and its own
# debris or a successor share ("HUBBLE" + a fragment is not a constellation)
_CONSTELLATION_MIN = 4
_sats_lock = threading.Lock()
_sats: dict = {}


def _sat_family(name: str) -> str:
    """The constellation or series a name belongs to: the leading word, as the
    catalogue names them ("STARLINK-1007", "GPS BIIR-2 (PRN 13)", "COSMOS 2251")."""
    word = re.split(r"[\s\-_/(]+", name.strip().upper(), maxsplit=1)[0]
    return word if word and not word.isdigit() else name.strip().upper()


def _regime(mean_motion: float, ecc: float) -> int:
    period = 1440.0 / max(mean_motion, 1e-6)          # minutes
    if ecc >= 0.25:
        return 3                                       # HEO (Molniya, transfer orbits)
    if period < 128.0:
        return 0                                       # LEO
    if 1300.0 <= period <= 1600.0:
        return 2                                       # GEO
    return 1                                           # MEO


def _download_satellites() -> tuple[Optional[list], bool]:
    """([{name, norad, intl, omm | (l1, l2)}], from CelesTrak) — CelesTrak, else
    SatNOGS. SatNOGS' list is never kept on disk: CelesTrak is asked again later."""
    try:
        rows = json.loads(_get(_SATS_URL, timeout=60).decode("utf-8"))
        if isinstance(rows, list) and len(rows) > 500:
            return [{"name": r.get("OBJECT_NAME") or "", "norad": int(r.get("NORAD_CAT_ID") or 0),
                     "intl": r.get("OBJECT_ID") or "", "omm": r} for r in rows], True
    except Exception as exc:
        _print(f"satellites not fetched from CelesTrak: {type(exc).__name__}")
    if _SATS_FILE.is_file() or _sats.get("data"):
        return None, False                             # keep the copy already here
    try:
        rows = json.loads(_get(_SATNOGS_URL, timeout=30).decode("utf-8"))
        return [{"name": r.get("tle0") or "", "norad": int(r.get("norad_cat_id") or 0), "intl": "",
                 "l1": r["tle1"], "l2": r["tle2"]} for r in rows if r.get("tle1") and r.get("tle2")], False
    except Exception as exc:
        _print(f"satellites not fetched from SatNOGS: {type(exc).__name__}")
        return None, False


def satellites() -> Optional[dict]:
    """The catalogue, ready to move: names, families, regimes and the orbit
    model of every object. None when sgp4 is missing or nothing was ever fetched."""
    if not _sgp4_ok():
        return None
    with _sats_lock:
        now = time.time()
        have = _sats.get("data")
        if have and now - have["loaded"] < _SATS_FRESH:
            return have
        try:
            age = now - _SATS_FILE.stat().st_mtime
        except OSError:
            age = None
        rows = None
        tried = _sats.get("tried", 0.0)
        if (age is None or age > _SATS_FRESH) and now - tried > _SATS_RETRY:
            _sats["tried"] = now
            rows, main = _download_satellites()
            if rows and main:
                try:
                    _SATS_FILE.parent.mkdir(parents=True, exist_ok=True)
                    tmp = _SATS_FILE.with_suffix(".tmp")
                    tmp.write_text(json.dumps(rows), encoding="utf-8")
                    tmp.replace(_SATS_FILE)
                except Exception as exc:
                    _print(f"satellites not saved: {exc}")
        if rows is None:
            if have:
                have["loaded"] = now                   # nothing newer: keep it
                return have
            try:
                rows = json.loads(_SATS_FILE.read_text(encoding="utf-8"))
            except Exception:
                return None
        data = _build_satellites(rows)
        if data:
            _sats["data"] = data
        return data or have


def _build_satellites(rows: list) -> Optional[dict]:
    from sgp4 import omm
    from sgp4.api import Satrec, SatrecArray
    recs, names, norad, intl, mm, ecc, inc = [], [], [], [], [], [], []
    for r in rows:
        try:
            s = Satrec()
            if r.get("omm"):
                omm.initialize(s, r["omm"])
            else:
                s = Satrec.twoline2rv(r["l1"], r["l2"])
        except Exception:
            continue
        recs.append(s)
        names.append(re.sub(r"^0\s+", "", str(r.get("name") or "").strip()))
        norad.append(int(r.get("norad") or s.satnum or 0))
        intl.append(str(r.get("intl") or ""))
        mm.append(s.no_kozai * 1440.0 / (2 * math.pi))    # rad/min → rev/day
        ecc.append(s.ecco)
        inc.append(math.degrees(s.inclo))
    if not recs:
        return None
    families = [_sat_family(n) for n in names]
    return {"array": SatrecArray(recs), "recs": recs, "names": names, "norad": np.array(norad),
            "intl": intl, "family": families, "mean_motion": np.array(mm), "ecc": np.array(ecc),
            "inc": np.array(inc),
            "regime": np.array([_regime(m, e) for m, e in zip(mm, ecc)], dtype=np.uint8),
            "loaded": time.time()}


def _teme_to_ecef_unit(r: np.ndarray, ts: float) -> np.ndarray:
    """TEME km → Earth-fixed, in Earth radii (the globe's own unit)."""
    gm = _gmst(_jd(np.array([ts])))[0]
    return _to_ecef(r, np.float64(gm)) / _EARTH_KM


def satellite_batch(t0: float, seconds: float, family: Optional[str] = None) -> Optional[dict]:
    """Where every object is at t0 and t0 + seconds. A straight line between
    the two is within ~1 km of the orbit for 30 s, so the view moves them
    smoothly between batches by itself."""
    cat = satellites()
    if not cat:
        return None
    jd = _jd(np.array([t0, t0 + seconds]))
    jd_i = np.floor(jd - 0.5) + 0.5
    err, r, _v = cat["array"].sgp4(jd_i, jd - jd_i)
    ok = (err[:, 0] == 0) & (err[:, 1] == 0) & np.isfinite(r).all(axis=(1, 2))
    if family:
        ok &= np.array([f == family for f in cat["family"]])
    idx = np.flatnonzero(ok)
    p0 = _teme_to_ecef_unit(r[idx, 0], t0).astype(np.float32)
    p1 = _teme_to_ecef_unit(r[idx, 1], t0 + seconds).astype(np.float32)
    return {"t0": t0, "t1": t0 + seconds, "p0": p0, "p1": p1, "index": idx,
            "regime": cat["regime"][idx], "family": family, "total": int(ok.sum())}


def find_satellite(query: str) -> tuple[Optional[int], Optional[str]]:
    """(one object's index, or a family) for what the user named: a NORAD
    number, a name ("Hubble", "ISS"), or a constellation ("Starlink")."""
    cat = satellites()
    q = re.sub(r"\s+", " ", str(query or "").strip().upper())
    if not cat or not q:
        return None, None
    if q.isdigit():
        hit = np.flatnonzero(cat["norad"] == int(q))
        return (int(hit[0]), None) if hit.size else (None, None)
    counts: dict = {}
    for f in cat["family"]:
        counts[f] = counts.get(f, 0) + 1
    names = [n.upper() for n in cat["names"]]
    exact = [i for i, n in enumerate(names) if n == q or n.split(" (")[0] == q
             or q in re.findall(r"\(([^)]*)\)", n)]
    if exact:
        return exact[0], None
    if counts.get(q, 0) >= _CONSTELLATION_MIN:
        return None, q
    contains = [i for i, n in enumerate(names) if q in n]
    if contains:
        fams = {cat["family"][i] for i in contains}
        fam = next(iter(fams))
        if len(fams) == 1 and counts.get(fam, 0) == len(contains) >= _CONSTELLATION_MIN:
            return None, fam
        return min(contains, key=lambda i: len(names[i])), None
    import difflib
    close = difflib.get_close_matches(q, list(counts), n=1, cutoff=0.8)
    if close and counts[close[0]] >= _CONSTELLATION_MIN:
        return None, close[0]
    close = difflib.get_close_matches(q, names, n=1, cutoff=0.75)
    return (names.index(close[0]), None) if close else (None, None)


def satellite_info(i: int, ts: Optional[float] = None) -> Optional[dict]:
    """One object now: what it is, where, and its whole orbit (Earth-fixed at
    this moment, in Earth radii) to draw."""
    cat = satellites()
    if not cat or not (0 <= i < len(cat["recs"])):
        return None
    ts = time.time() if ts is None else ts
    sat = cat["recs"][i]
    period_min = 1440.0 / max(cat["mean_motion"][i], 1e-6)
    stamps = ts + np.linspace(0.0, period_min * 60.0, 181)
    jd = _jd(stamps)
    jd_i = np.floor(jd - 0.5) + 0.5
    err, r, v = sat.sgp4_array(jd_i, jd - jd_i)
    if err[0] != 0:
        return None
    gm = _gmst(_jd(np.array([ts])))[0]
    orbit = (_to_ecef(r, np.full(len(r), gm)) / _EARTH_KM)[err == 0]
    lat, lon, alt = (float(a[0]) for a in _geodetic(_to_ecef(r[:1], _gmst(jd[:1]))))
    a_km = float(42241.0977 / cat["mean_motion"][i] ** (2.0 / 3.0))   # semi-major axis, n in rev/day
    e = float(cat["ecc"][i])
    sun = _to_ecef(_sun_eci(jd[:1]), _gmst(jd[:1]))[0]
    here = _to_ecef(r[:1], _gmst(jd[:1]))[0]
    d = float(here @ sun)
    intl = cat["intl"][i]
    return {"index": i, "name": cat["names"][i], "norad": int(cat["norad"][i]), "intl": intl,
            "launched": intl[:4] if re.match(r"\d{4}-", intl) else None,
            "family": cat["family"][i], "regime": REGIMES[int(cat["regime"][i])],
            "lat": lat, "lon": lon, "alt_km": alt, "speed_kmh": float(np.linalg.norm(v[0])) * 3600,
            "period_min": float(period_min), "inclination": float(cat["inc"][i]),
            "apogee_km": a_km * (1 + e) - _A_KM, "perigee_km": a_km * (1 - e) - _A_KM,
            "sunlit": d > 0 or float(np.linalg.norm(here - d * sun)) > _A_KM,
            "orbit": orbit.astype(np.float32)}


def satellite_census(family: Optional[str] = None) -> Optional[dict]:
    """How many objects of each regime and the largest families — for the
    legend and for the model."""
    cat = satellites()
    if not cat:
        return None
    pick = np.ones(len(cat["names"]), bool) if not family else np.array([f == family for f in cat["family"]])
    counts: dict = {}
    for f, on in zip(cat["family"], pick):
        if on:
            counts[f] = counts.get(f, 0) + 1
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:6]
    reg = np.bincount(cat["regime"][pick], minlength=4)
    return {"total": int(pick.sum()), "regimes": {REGIMES[k]: int(reg[k]) for k in range(4)},
            "largest_families": {k: v for k, v in top if v > 1}}


# ─────────────────────────────────────────────────────────────────────────────
# City lights on the night side
# ─────────────────────────────────────────────────────────────────────────────
#
# NASA's Black Marble (VIIRS night lights) from NASA GIBS, keyless, one
# 4096 × 2048 picture (~2 s) kept on disk. Only the lights are kept: the
# picture's dim blue land and snow are removed by colour (lights are warm,
# the land is blue), so the globe's own colours stay underneath.

_LIGHTS_URL = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap"
               "&VERSION=1.3.0&LAYERS=VIIRS_Black_Marble&CRS=EPSG:4326&BBOX=-90,-180,90,180"
               "&WIDTH=4096&HEIGHT=2048&FORMAT=image/jpeg")
_LIGHTS_FILE = OUT_DIR / "night_lights.jpg"
_lights_lock = threading.Lock()
_lights: dict = {}


def night_lights() -> Optional[np.ndarray]:
    """Light intensity 0..255 (uint8, 2048 × 4096, equirectangular)."""
    with _lights_lock:
        if "grid" in _lights:
            return _lights["grid"]
        if time.time() - _lights.get("failed", 0.0) < 600:
            return None
        from core.qt.QtGui import QImage
        raw = None
        try:
            raw = _LIGHTS_FILE.read_bytes()
        except OSError:
            try:
                raw = _get(_LIGHTS_URL, timeout=60)
                _LIGHTS_FILE.parent.mkdir(parents=True, exist_ok=True)
                _LIGHTS_FILE.write_bytes(raw)
            except Exception as exc:
                _print(f"night lights not fetched: {type(exc).__name__}")
                _lights["failed"] = time.time()
                return None
        img = QImage.fromData(raw)
        if img.isNull():
            _lights["failed"] = time.time()
            return None
        rgb = view._rgba_from_qimage(img)[..., :3].astype(np.float32) / 255.0
        light = np.clip((rgb[..., 0] - 0.55 * rgb[..., 2] - 0.05) * 1.6, 0.0, 1.0)
        _lights["grid"] = (light * 255).astype(np.uint8)
        return _lights["grid"]


# ─────────────────────────────────────────────────────────────────────────────
# Countries
# ─────────────────────────────────────────────────────────────────────────────
#
# The outline under the cursor is the country (_planet_view.country_index). Its
# name in the user's language comes from CLDR (Babel), from its ISO code - no
# list here. The facts come from Wikidata, keyless, in the user's language
# (capital, population, area, official languages, the flag), kept for a month;
# currencies and time zones from CLDR, the clock from the system's zone data.
# (REST Countries was the first choice: its keyless versions were taken down,
# measured 2026-11-01.)

_WIKIDATA = "https://www.wikidata.org/w/api.php"
_FLAG_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/{file}?width=160"
_KM2 = "http://www.wikidata.org/entity/Q712226"
_country_memo = _Memo(ttl=3600, size=300)


def _language_code() -> str:
    """The language the view's words are in (a code like 'tr' or 'pt-BR'): the
    interface's first - country names, card words and facts are part of the
    window - then the conversation's, then the system's."""
    for get in (lambda: __import__("core.i18n", fromlist=["current"]).current(),
                lambda: __import__("core.language", fromlist=["current"]).current()):
        try:
            code = str(get() or "").strip()
            if code:
                return code
        except Exception:
            pass
    try:
        from core.qt.QtCore import QLocale
        return QLocale.system().name()
    except Exception:
        return "en"


def _babel_locale(code: Optional[str] = None):
    try:
        from babel import Locale
        return Locale.parse((code or _language_code()).replace("-", "_"))
    except Exception:
        try:
            from babel import Locale
            return Locale.parse((code or _language_code()).split("-")[0].split("_")[0])
        except Exception:
            return None


def _alpha2(numeric: str) -> Optional[str]:
    """ISO 3166 numeric → alpha-2, from CLDR's own territory aliases."""
    try:
        from babel.core import get_global
        got = get_global("territory_aliases").get(str(numeric).zfill(3))
        return got[0] if got and len(got[0]) == 2 else None
    except Exception:
        return None


def view_country_name(lat: float, lon: float) -> Optional[str]:
    view.country_index()
    c = view.country_at(lat, lon)
    return country_name(c) if c else None


def country_name(country: dict, code: Optional[str] = None) -> str:
    a2 = _alpha2(country.get("id") or "")
    loc = _babel_locale(code)
    if a2 and loc is not None:
        name = loc.territories.get(a2)
        if name:
            return name
    return country.get("name") or ""


def _wikidata(params: dict) -> dict:
    url = _WIKIDATA + "?" + urllib.parse.urlencode(dict(params, format="json"))
    return _get_json(url, timeout=12) or {}


def _best(claims: list) -> list:
    """Wikidata's own choice: preferred values if any, else the normal ones."""
    live = [c for c in claims or [] if c.get("rank") != "deprecated"]
    preferred = [c for c in live if c.get("rank") == "preferred"]
    return preferred or live


def _latest(claims: list) -> Optional[dict]:
    """The value with the newest 'point in time' (P585) - populations are kept by year."""
    def when(c):
        q = (c.get("qualifiers") or {}).get("P585") or []
        return str(((q[0].get("datavalue") or {}).get("value") or {}).get("time") or "") if q else ""
    pool = _best(claims)
    return max(pool, key=when) if pool else None


def _value(claim: Optional[dict]):
    return ((claim or {}).get("mainsnak") or {}).get("datavalue", {}).get("value")


def _country_facts(country: dict, lang: str) -> Optional[dict]:
    """{"capital", "population", "area_km2", "languages", "flag_file"} from
    Wikidata in `lang`, from the cache or asked once (3 small requests)."""
    a2 = _alpha2(country.get("id") or "")
    if not a2:
        return None
    key = f"country:{a2}:{lang}"
    with _cache_lock:
        hit = _load_cache().get(key)
    if isinstance(hit, dict) and time.time() - hit.get("at", 0) < 30 * 86400:
        return hit.get("data")

    def fetch():
        try:
            found = _wikidata({"action": "query", "list": "search", "srlimit": 1,
                               "srsearch": f"haswbstatement:P297={a2}"})
            qid = (((found.get("query") or {}).get("search") or [{}])[0]).get("title")
            if not qid:
                return None
            claims = (_wikidata({"action": "wbgetentities", "ids": qid, "props": "claims"})
                      .get("entities", {}).get(qid, {}).get("claims") or {})
            capital = [(_value(c) or {}).get("id") for c in _best(claims.get("P36"))]
            langs = [(_value(c) or {}).get("id") for c in _best(claims.get("P37"))][:3]
            ids = [i for i in capital[:1] + langs if i]
            labels = {}
            if ids:
                ents = _wikidata({"action": "wbgetentities", "ids": "|".join(ids), "props": "labels",
                                  "languages": f"{lang}|en", "languagefallback": 1}).get("entities") or {}
                for i, e in ents.items():
                    lab = e.get("labels") or {}
                    labels[i] = ((lab.get(lang) or lab.get("en") or {}).get("value") or "")
            pop = _value(_latest(claims.get("P1082")))
            areas = [(_value(c) or {}) for c in _best(claims.get("P2046"))]
            area = next((a for a in areas if a.get("unit") == _KM2), None)
            flag = _value((_best(claims.get("P41")) or [None])[0])
            return {"capital": labels.get(capital[0], "") if capital and capital[0] else "",
                    "population": float(pop["amount"]) if isinstance(pop, dict) else None,
                    "area_km2": float(area["amount"]) if area else None,
                    "languages": [labels[i] for i in langs if labels.get(i)],
                    "flag_file": flag if isinstance(flag, str) else None}
        except Exception as exc:
            _print(f"country facts not fetched: {type(exc).__name__}")
            return None
    data = _country_memo.get(key, fetch)
    if data:
        with _cache_lock:
            cache = _load_cache()
            cache[key] = {"at": time.time(), "data": data}
            _save_cache(cache)
    return data


def _local_times(a2: str) -> list[str]:
    """The clock now in the country's time zones (CLDR's zones, the system's rules)."""
    try:
        import zoneinfo
        from babel.core import get_global
        zones = get_global("territory_zones").get(a2) or []
        now = datetime.now(timezone.utc)
        offsets = set()
        for z in zones:
            try:
                offsets.add(now.astimezone(zoneinfo.ZoneInfo(z)).utcoffset().total_seconds())
            except Exception:
                continue
        if not offsets:
            return []
        return [time.strftime("%H:%M", time.gmtime(now.timestamp() + o))
                for o in sorted({min(offsets), max(offsets)})]
    except Exception:
        return []


def _num_text(value: float, loc, compact: bool = False) -> str:
    try:
        from babel import numbers
        if compact:
            return numbers.format_compact_decimal(value, format_type="short", locale=loc, fraction_digits=1)
        return numbers.format_decimal(round(value), locale=loc)
    except Exception:
        return f"{value:,.0f}".replace(",", " ")


# The card's words, translated once per language like the buttons (_Provider.labels)
CARD_LABELS = {"capital": "Capital", "population": "Population", "area": "Area",
               "currency": "Currency", "languages": "Languages", "time": "Local time"}


def country_card(country: dict) -> dict:
    """{"lines": card lines, "flag": PNG bytes or None, "facts": for the model}."""
    loc = _babel_locale()
    lang = (loc.language if loc is not None else "en") or "en"
    words = dict(CARD_LABELS)
    try:
        words.update(_PROVIDER.labels(CARD_LABELS, "card_labels") or {})
    except Exception:
        pass
    a2 = _alpha2(country.get("id") or "")
    name = country_name(country)
    data = _country_facts(country, lang) or {}
    lines = [("big", "#eaf6ff", name)]
    facts: dict = {"country": name, "english_name": country.get("name"), "iso_code": a2}
    if data.get("capital"):
        lines.append(("mid", None, f"{words['capital']}: {data['capital']}"))
        facts["capital"] = data["capital"]
    if data.get("population"):
        lines.append(("small", None, f"{words['population']}: {_num_text(data['population'], loc, compact=True)}"))
        facts["population"] = int(data["population"])
    if data.get("area_km2"):
        lines.append(("small", None, f"{words['area']}: {_num_text(data['area_km2'], loc)} km²"))
        facts["area_km2"] = round(data["area_km2"])
    try:
        from babel import numbers
        codes = numbers.get_territory_currencies(a2, tender=True) if a2 else []
        if codes:
            names = [f"{numbers.get_currency_name(c, locale=loc)} ({numbers.get_currency_symbol(c, locale=loc)})"
                     for c in codes[:2]]
            lines.append(("small", None, f"{words['currency']}: " + ", ".join(names)[:60]))
            facts["currencies"] = codes[:2]
    except Exception:
        pass
    if data.get("languages"):
        lines.append(("small", None, f"{words['languages']}: " + ", ".join(data["languages"])[:60]))
        facts["official_languages"] = data["languages"]
    times = _local_times(a2) if a2 else []
    if times:
        lines.append(("small", None, f"{words['time']}: " + " – ".join(times)))
        facts["local_time"] = " to ".join(times)
    flag = None
    if data.get("flag_file"):
        url = _FLAG_URL.format(file=urllib.parse.quote(data["flag_file"].replace(" ", "_")))
        try:
            flag = _flag_memo.get(url, lambda: _get(url, timeout=8))
        except Exception:
            flag = None
    return {"lines": lines, "flag": flag, "facts": facts}


_flag_memo = _Memo(ttl=86400, size=64)


# ─────────────────────────────────────────────────────────────────────────────
# The view — one state every picture comes from, and that voice moves
# ─────────────────────────────────────────────────────────────────────────────

_view_lock = threading.Lock()
_view_gen = [0]
_state: dict = {"now": None, "history": deque(maxlen=15)}


def _enabled_layers() -> set:
    on = {"quakes", "iss", "weather"}
    if _flag(_setting("show_events", True), True):
        on.add("events")
    if _flag(_setting("show_aircraft", True), True):
        on.add("aircraft")
    if _flag(_setting("show_aurora", True), True):
        on.add("aurora")
    if _flag(_setting("show_lights", True), True):
        on.add("lights")
    return on


def _new_state(center: tuple, span: float, **extra) -> dict:
    """A view: where it looks, how far away it is, and what it shows."""
    current = _state["now"] or {}
    layers = extra.pop("layers", None)
    return {"center": (float(center[0]), float(center[1])),
            "span": max(MIN_SPAN, min(MAX_SPAN, float(span))),
            "style": extra.pop("style", None) or current.get("style") or _default_style(),
            "layers": set(layers if layers is not None else current.get("layers") or _enabled_layers()),
            "place": extra.pop("place", None), "pins": extra.pop("pins", []),
            "lines": extra.pop("lines", []), "focus_iss": extra.pop("focus_iss", False),
            "card_place": extra.pop("card_place", None), **extra}


def _out(kind: str) -> Path:
    try:
        files = sorted(OUT_DIR.glob("*.png"), key=lambda f: f.stat().st_mtime, reverse=True)
        for old in files[20:]:            # ~1 MB each
            old.unlink(missing_ok=True)
    except Exception:
        pass
    return OUT_DIR / f"{kind}_{time.strftime('%Y%m%d_%H%M%S')}_{int(time.time() * 1000) % 1000:03d}.png"


def _show(player, path: Optional[str], title: str, unasked: bool = False) -> str:
    """Put a picture on the HUD. 'shown', 'saved' (no HUD to show it on),
    'kept_off' (an unasked picture never covers a video) or 'none'."""
    if not path:
        return "none"
    if not player or not hasattr(player, "show_image"):
        return "saved"
    try:
        if unasked and callable(getattr(player, "video_is_playing", None)) and player.video_is_playing():
            return "kept_off"
        with _view_lock:
            _view_gen[0] += 1                 # any live view of ours stops here
        player.show_image(path, title)
        return "shown"
    except Exception as exc:
        _print(f"picture not shown: {exc}")
        return "saved"


def _panel(player, title: str, body: str) -> None:
    if player:
        try:
            player.show_content(title, body)
        except Exception:
            pass


def _render(st: dict, preset: Optional[dict] = None, focus_ref: Any = None,
            quick: bool = False, draw: bool = True) -> tuple[Optional[str], dict]:
    """Draw a view state. Returns (picture path, facts about what it shows).

    Everything the view needs is fetched at once, in parallel; `preset` hands in
    data an action already has (its own quake list) so nothing is asked twice.
    `quick` is for the frames of a moving picture: nothing slow is asked — the
    place-name lookup allows one request a second and would set the frame rate.
    """
    preset = preset or {}
    units = _units()
    lat0, lon0 = st["center"]
    span = st["span"]
    globe = span >= MAP_SPAN
    on = st["layers"]
    home = _home()
    card_place = st.get("card_place")

    jobs: dict = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        if "quakes" in on and "quakes" not in preset:
            jobs["quakes"] = pool.submit(quakes_for_view, lat0, lon0, span)
        if "iss" in on or st.get("focus_iss"):
            jobs["iss"] = pool.submit(iss_state, None, True)
        if "events" in on and "events" not in preset:
            jobs["events"] = pool.submit(_events_feed.get, 2.5)
        if "aircraft" in on and not globe and span <= AIRCRAFT_SPAN:
            jobs["aircraft"] = pool.submit(fetch_aircraft, lat0, lon0, span * 1.35)
        if "weather" in on and (card_place or not globe) and not quick:
            spot = card_place or {"lat": lat0, "lon": lon0}
            jobs["weather"] = pool.submit(weather, spot["lat"], spot["lon"])
        if not quick:
            jobs["under"] = pool.submit(what_is_under, lat0, lon0, span)
        got = {k: f.result() for k, f in jobs.items()}

    layers = dict(_stamp(), sun=subsolar(time.time()))
    if home:
        layers["home"] = {"lat": home["lat"], "lon": home["lon"], "label": home.get("label") or ""}
    facts: dict = {"view": "globe" if globe else "map",
                   "centre": f"{lat0:.4f}, {lon0:.4f}",
                   "centre_is_over": got.get("under") or "open water or unnamed",
                   "visible_height": fmt_km(span * 2, units)}
    quakes = preset.get("quakes", got.get("quakes"))
    if quakes is not None:
        layers["quakes"] = _quake_layer(quakes)
        facts["quakes_on_view"] = len(quakes)
        if focus_ref is not None:
            layers["focus"] = next((q for q in layers["quakes"] if q["ref"] is focus_ref), None)
    events = preset.get("events", got.get("events"))
    if events is not None:
        layers["events"] = _event_layer(events, span)
        if not globe:                                   # roughly what the map's window holds
            reach = span * 2.0
            layers["events"] = [e for e in layers["events"]
                                if distance_km(lat0, lon0, e["lat"], e["lon"]) <= reach]
        facts["disasters_on_view"] = len(layers["events"])
    elif "events" in on:
        facts["disasters"] = "still loading — ask again in a few seconds"
    planes = got.get("aircraft")
    if planes is not None:
        layers["aircraft"] = planes
        facts["aircraft_in_view"] = sum(1 for a in planes if not a["on_ground"])
    iss = got.get("iss")
    if iss:
        layers["iss"] = iss
        facts["iss_over"] = f"{iss['lat']:.1f}, {iss['lon']:.1f}"
    if globe and "aurora" in on:
        layers["aurora"] = _aurora_layer()
    for key in ("pins", "lines", "radius_m"):
        if st.get(key):
            layers[key] = st[key]
    wx = got.get("weather")
    if st.get("card"):
        layers["card"] = st["card"]
        if wx:
            facts.update(_weather_facts(wx, units))
    elif st.get("focus_iss") and iss:
        layers["card"] = _iss_card(iss, units)
    elif wx:
        label = (card_place or {}).get("label") or (got.get("under") or "").split(",")[0] \
            or f"{lat0:.2f}, {lon0:.2f}"
        layers["card"] = _weather_card(label, wx, units)
        facts.update(_weather_facts(wx, units))
    elif iss and globe:
        layers["card"] = _iss_card(iss, units)

    if not draw:
        return None, facts
    if globe:
        path = view.render_globe(_out("globe"), center=(lat0, lon0), layers=layers, accent=_accent(),
                                 span_km=span)
    else:
        path, used = view.render_map(_out("map"), center=(lat0, lon0), radius_m=span * 1000,
                                     layers=layers, accent=_accent(), style=st["style"], units=units)
        facts["basemap"] = used
    return path, facts


# ── the live view ────────────────────────────────────────────────────────────

class _Provider:
    """What the live view asks for, from its own worker threads. Everything
    here goes through the same caches as the rest of the plugin."""

    def units(self) -> str:
        return _units()

    def home(self) -> Optional[dict]:
        h = _home()
        return {"lat": h["lat"], "lon": h["lon"], "label": h.get("label") or ""} if h else None

    def events(self) -> Optional[list]:
        found = _events_feed.get(0.0)
        return [dict(e, label=_event_label(e)) for e in found] if found is not None else None

    def quakes(self, lat: float, lon: float, span: float) -> Optional[list]:
        return quakes_for_view(lat, lon, span)

    def aircraft(self, lat: float, lon: float, span: float) -> Optional[list]:
        return fetch_aircraft(lat, lon, span * 1.35)

    def iss(self) -> Optional[dict]:
        return iss_state(tracks=True)

    def iss_at(self, ts: float) -> Optional[tuple]:
        if not _sgp4_ok():
            return None
        prop = _propagate(np.array([ts]))
        if prop is None or not prop["ok"][0]:
            return None
        lat, lon, _ = _geodetic(prop["ecef"])
        return float(lat[0]), float(lon[0])

    def aurora(self) -> Optional[np.ndarray]:
        return _aurora_layer()

    def sun(self, ts: float) -> tuple:
        return subsolar(ts)

    def card(self, lat: float, lon: float, span: float, place: Optional[dict]) -> list:
        spot = place or {"lat": lat, "lon": lon}
        with ThreadPoolExecutor(max_workers=2) as pool:
            fw = pool.submit(weather, spot["lat"], spot["lon"]) if span < MAP_SPAN or place else None
            fu = pool.submit(what_is_under, lat, lon, span) if not place else None
            wx = fw.result() if fw else None
            under = fu.result() if fu else None
        label = (place or {}).get("label") or (under or "").split(",")[0].strip()
        if wx:
            return _weather_card(label or f"{lat:.2f}, {lon:.2f}", wx, _units())
        return [("big", "#eaf6ff", label)] if label else []

    def labels(self, base: dict, kind: str = "ui_labels") -> Optional[dict]:
        """The live view's button labels in the user's language.

        The language is the one JARVIS remembers the user speaking, else the
        system's. English needs nothing; any other is translated once by the
        model — through core.gemini, so it also works on another provider — and
        kept, so this costs one short request per language, ever."""
        language = _user_language()
        if not language or language.lower().startswith(("en", "english")):
            return None
        key = f"{kind}:{language.lower()}"
        with _cache_lock:
            hit = _load_cache().get(key)
        if isinstance(hit, dict) and set(hit) >= set(base):
            return hit
        try:
            from core import gemini
            prompt = ("Translate the values of this JSON object into the language named "
                      f"'{language}'. They are short labels on a map (button tooltips, card "
                      "headings), so keep them short and natural for that language. Keep every "
                      "key unchanged. Return "
                      "only the JSON object: " + json.dumps(base, ensure_ascii=False))
            got = gemini.as_json(prompt, tier=gemini.FAST)
        except Exception as exc:
            _print(f"button labels not translated: {type(exc).__name__}")
            return None
        if not isinstance(got, dict):
            return None
        clean = {k: str(got.get(k) or "").strip()[:60] for k in base}
        if sum(1 for v in clean.values() if v) < len(base) * 0.8:
            return None
        clean = {k: v or base[k] for k, v in clean.items()}
        with _cache_lock:
            cache = _load_cache()
            cache[key] = clean
            _save_cache(cache)
        return clean

    def satellites(self, t0: float, seconds: float, family: Optional[str]) -> Optional[dict]:
        return satellite_batch(t0, seconds, family)

    def satellite(self, index: int) -> Optional[dict]:
        return satellite_info(index)

    def place_name(self, lat: float, lon: float, span: float) -> Optional[str]:
        """What a pin dropped by hand is on: a town close up, a country from afar."""
        return what_is_under(lat, lon, min(span, 100.0)) or view_country_name(lat, lon)

    def route_facts(self, km: float) -> dict:
        return {"km": km, "distance": fmt_km(km, _units()), "flight": _hm_text(flight_hours(km))}

    def hands_preview(self) -> bool:
        return _flag(_setting("hands_preview", True), True)

    def satellite_names(self) -> Optional[list]:
        """The names of the catalogue already loaded — never fetches (GUI thread)."""
        data = _sats.get("data")
        return data["names"] if data else None

    def satellite_census(self, family: Optional[str]) -> Optional[dict]:
        return satellite_census(family)

    def night_lights(self) -> Optional[np.ndarray]:
        return night_lights()

    def countries(self):
        return view.country_index()

    def country_name(self, country: dict) -> str:
        return country_name(country)

    def country_card(self, country: dict) -> dict:
        return country_card(country)

    def credit(self, style: str) -> str:
        if style == "globe":
            return view.NASA_CREDIT
        spec = view.MAP_STYLES.get(style)
        if not spec:
            return ""
        parts = [view._credit(spec["base"])]
        if view._credit(spec["labels"]) not in parts:
            parts.append(view._credit(spec["labels"]))
        return " | ".join(parts)

    def satellite_texture(self):
        """The whole Earth in satellite imagery, 4096 × 2048, fetched once (~7 s)."""
        from core.qt.QtGui import QImage
        path = OUT_DIR / "earth_bluemarble.jpg"           # the old Esri copy is not reused
        raw = None
        try:
            if path.is_file():
                raw = path.read_bytes()
        except Exception:
            raw = None
        if raw is None:
            raw = _get(_SAT_WORLD, timeout=90)
            try:
                OUT_DIR.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            except Exception:
                pass
        img = QImage.fromData(raw)
        if img.isNull():
            return None
        # the service leaves a few black rows at the poles: repeat the nearest real row
        arr = view._rgba_from_qimage(img)
        rows = arr[..., :3].mean(axis=(1, 2))
        good = np.flatnonzero(rows > 12)
        if len(good):
            arr[: good[0]] = arr[good[0]]
            arr[good[-1] + 1:] = arr[good[-1]]
        return view._qimage_from_array(arr)


def _user_language() -> str:
    """The language the view's words are written in: the interface's (the one
    the user chose for the window), else the one the assistant heard them
    speak, else the system's. A language NAME, for a model prompt."""
    try:
        from core import i18n
        return i18n.english_name(i18n.current())
    except Exception:
        pass
    try:
        from memory.memory_manager import load_memory
        entry = (load_memory().get("identity") or {}).get("language")
        value = entry.get("value") if isinstance(entry, dict) else entry
        if value and str(value).strip():
            return str(value).strip()
    except Exception:
        pass
    try:
        from core.qt.QtCore import QLocale
        return QLocale.languageToString(QLocale.system().language())
    except Exception:
        return ""


# The whole Earth for the globe: NASA's Blue Marble (public data, allowed in a
# paid product and kept on disk; Esri's keyless export was for non-commercial
# use only). 4096 x 2048 in one request, ~7 s, once.
_SAT_WORLD = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap"
              "&VERSION=1.3.0&LAYERS=BlueMarble_NextGeneration&CRS=EPSG:4326&BBOX=-90,-180,90,180"
              "&WIDTH=4096&HEIGHT=2048&FORMAT=image/jpeg")
_PROVIDER = _Provider()


def _live_module():
    try:
        from plugins import _planet_live as live
    except ImportError:  # loaded outside the package
        import _planet_live as live  # type: ignore
    return live


def _live_view(player, open_it: bool = True):
    """The live view, opened if asked — or None when pictures are used instead:
    the setting says so, there is no Qt window here, or the view cannot open."""
    if str(_setting("view_mode", "live")).strip().lower() != "live":
        return None
    try:
        from core.qt.QtWidgets import QApplication
        if QApplication.instance() is None:
            return None
        live = _live_module()
    except Exception as exc:
        _print(f"live view unavailable: {exc}")
        return None
    _tell_model_what_is_shown()
    if not open_it:
        current = live.current()
        return current if current is not None and current.isVisible() else None
    return view._on_gui_thread(lambda: live.ensure_view(player, _PROVIDER, _accent()))


def _situation_line() -> str:
    try:
        w = _live_module().current()
        return w.situation() if w is not None else ""
    except Exception:
        return ""


def _tell_model_what_is_shown() -> None:
    """core/situation (where the app has it): with every request the model is
    told what the open view shows and what is selected on it - so "tell me
    about this country" or "what is that satellite?" mean the one on screen."""
    try:
        from core import situation
        situation.register(_NS, _situation_line)
    except Exception:
        pass


def _on_live(widget, fn):
    """Run `fn(widget)` on the GUI thread and return its result."""
    return view._on_gui_thread(lambda: fn(widget))


def _title(st: dict) -> str:
    label = (st.get("place") or {}).get("label") or st.get("title") or st.get("under") or ""
    return ("⊕ " if st["span"] >= MAP_SPAN else "▦ ") + label[:40]


def _present(st: dict, player, *, remember: bool = True, preset=None, focus_ref=None,
             title: Optional[str] = None, unasked: bool = False) -> tuple[str, dict]:
    """Make `st` the current view: fly the live view there, or draw a picture;
    remember the view before it either way."""
    lv = _live_view(player, open_it=not unasked)
    if lv is not None:
        shown_state = dict(st, preset=dict(preset or {}), focus_ref=focus_ref)
        _on_live(lv, lambda w: w.show_state(shown_state))
        _, facts = _render(st, preset, focus_ref, draw=False)
        under = str(facts.get("centre_is_over") or "")
        st["under"] = "" if under.startswith("open water") else under.split(",")[0].strip()
        if remember and _state["now"] is not None:
            _state["history"].append(_state["now"])
        _state["now"] = st
        facts["controls"] = "the user can also drag, scroll-zoom, double-click and click items on the view"
        return "live", facts
    if unasked and st.get("_live_only"):
        return "none", {}
    path, facts = _render(st, preset, focus_ref)
    under = str(facts.get("centre_is_over") or "")
    st["under"] = "" if under.startswith("open water") else under.split(",")[0].strip()
    if remember and _state["now"] is not None:
        _state["history"].append(_state["now"])
    _state["now"] = st
    return _show(player, path, title or _title(st)), facts


# ── live pictures: following the ISS, spinning the globe ─────────────────────

def _live_loop(player, gen: int, until: float, mode: str) -> None:
    """Keep the picture moving. Stops the moment the picture is closed (checked
    every half second, so a video opened afterwards is never covered), when
    another picture of ours replaces it, or at `until`."""
    last = 0.0
    step = 10.0 if mode == "iss" else 1.2
    while time.time() < until:
        time.sleep(0.5)
        if _view_gen[0] != gen:
            return
        try:
            if callable(getattr(player, "video_is_playing", None)) and not player.video_is_playing():
                return
        except Exception:
            return
        if time.time() - last < step:
            continue
        last = time.time()
        st = _state["now"]
        if not st:
            return
        if mode == "iss":
            state = iss_state()
            if state:
                st = dict(st, center=(state["lat"], state["lon"]))
        else:
            lat, lon = st["center"]
            st = dict(st, center=(lat, (lon + 12.0 + 540.0) % 360.0 - 180.0), card_place=None, place=None,
                      under="", title="")
        _state["now"] = st
        path, _ = _render(st, quick=True)
        if path and _view_gen[0] == gen:
            try:
                player.show_image(path, _title(st))
            except Exception:
                return


def _start_live(player, seconds: float, mode: str) -> Optional[int]:
    if seconds <= 0:
        return None
    lv = _live_view(player, open_it=False)
    if lv is not None:
        seconds = min(seconds, 30 * 60)
        if mode == "spin":
            _on_live(lv, lambda w: w.spin(seconds))
        else:
            _on_live(lv, lambda w: w.follow_iss(seconds))
        return int(seconds)
    if not player or not hasattr(player, "show_image"):
        return None
    seconds = min(seconds, 30 * 60)
    threading.Thread(target=_live_loop, args=(player, _view_gen[0], time.time() + seconds, mode),
                     daemon=True, name="planet-live").start()
    return int(seconds)


# ─────────────────────────────────────────────────────────────────────────────
# The earthquake watch
# ─────────────────────────────────────────────────────────────────────────────

class _Watch:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.thread: Optional[threading.Thread] = None
        self.config: dict = {}
        self.alerted: dict[str, float] = {}
        self.spoken = deque()
        self.polls = 0
        self.failures = 0
        self.last_error = ""
        self.last_alert: Optional[dict] = None

    def running(self) -> bool:
        return bool(self.thread and self.thread.is_alive() and not self.stop.is_set())


_watch = _Watch()


def _say(player, instruction: str) -> None:
    if player and hasattr(player, "request_say"):
        try:
            player.request_say(instruction)
        except Exception:
            pass


def _watch_poll(cfg: dict) -> tuple[Optional[list], str]:
    """New-enough quakes that meet either the local or the worldwide rule."""
    since = time.time() - 2 * 3600
    local, _, problem = fetch_quakes(cfg["lat"], cfg["lon"], cfg["radius_km"], cfg["min_mag"], since)
    found = list(local or [])
    if cfg["global_min"]:
        world, _, p2 = fetch_quakes(None, None, None, cfg["global_min"], since)
        if world:
            found = merge_quakes(found, world)
        problem = "; ".join(x for x in (problem, p2) if x)
        if local is None and world is None:
            return None, problem
    elif local is None:
        return None, problem
    return found, problem


def _is_new(q: dict, alerted: dict) -> bool:
    return not any(i in alerted for i in q.get("ids", [q["id"]]))


def _watch_loop(player) -> None:
    w, cfg, units = _watch, _watch.config, _units()
    home = {"lat": cfg["lat"], "lon": cfg["lon"], "label": cfg["label"]}
    first = True
    while not w.stop.is_set():
        if cfg["until"] and time.time() >= cfg["until"]:
            _log(player, "Earthquake watch finished.")
            _say(player, "The earthquake watch the user asked for has just ended. Mention it in one "
                         "short sentence.")
            break
        started = time.time()
        quakes, problem = _watch_poll(cfg)
        w.polls += 1
        if quakes is None:
            w.failures += 1
            w.last_error = problem
            if w.failures == 5:
                _log(player, f"Earthquake watch: the services are not answering ({problem}).")
                _say(player, "Tell the user in one short sentence that the earthquake watch cannot "
                             "reach the earthquake services right now and keeps trying.")
        else:
            if w.failures >= 5:
                _log(player, "Earthquake watch: the services are answering again.")
            w.failures, w.last_error = 0, ""
            now = time.time()
            if first:
                # What was already reported when the watch started is not news.
                for q in quakes:
                    for i in q.get("ids", [q["id"]]):
                        w.alerted[i] = now
                first = False
            else:
                fresh = [q for q in quakes if _is_new(q, w.alerted) and now - q["time"] < 3600]
                for q in fresh:
                    for i in q.get("ids", [q["id"]]):
                        w.alerted[i] = now
                if fresh:
                    _announce(player, fresh, cfg, home, units)
            for key in [k for k, t in w.alerted.items() if now - t > 6 * 3600]:
                w.alerted.pop(key, None)
        w.stop.wait(max(5.0, cfg["interval"] - (time.time() - started)))
    with w.lock:
        w.stop.set()


def _announce(player, fresh: list, cfg: dict, home: dict, units: str) -> None:
    w = _watch
    fresh = sorted(fresh, key=lambda q: -(q["mag"] or 0))
    main = fresh[0]
    w.last_alert = main
    for q in fresh:
        _log(player, _quake_line(q, units, home).replace("\n    ", " — "))
    _panel(player, f"◉ M{main['mag'] or 0:.1f}", "\n\n".join(_quake_line(q, units, home) for q in fresh[:5]))
    if _flag(_setting("show_on_alert", True), True):
        d = distance_km(home["lat"], home["lon"], main["lat"], main["lon"])
        if d <= cfg["radius_km"]:
            # between the user and the epicentre, both on screen with a margin
            center, span = _midpoint((home["lat"], home["lon"]), (main["lat"], main["lon"])), max(60.0, d * 0.7)
        else:
            center, span = (main["lat"], main["lon"]), 6371.0
        st = _new_state(center, span, layers={"quakes", "weather"} if span < MAP_SPAN else {"quakes"},
                        title=f"M{main['mag'] or 0:.1f}")
        if _live_view(player, open_it=False) is not None:
            _present(st, player, preset={"quakes": fresh}, focus_ref=main, unasked=True)
            path = None
        else:
            path, _ = _render(st, preset={"quakes": fresh}, focus_ref=main)
        if path and _show(player, path, f"◉ M{main['mag'] or 0:.1f}", unasked=True) == "shown":
            if _state["now"] is not None:
                _state["history"].append(_state["now"])
            _state["now"] = st
    now = time.time()
    while w.spoken and now - w.spoken[0] > 3600:
        w.spoken.popleft()
    if len(w.spoken) >= _ALERTS_PER_HOUR:
        return
    w.spoken.append(now)
    lines = ["; ".join(f"{k}: {v}" for k, v in _clean(_quake_facts(q, units, home)).items())
             for q in fresh[:3]]
    _say(player,
         f"[Earthquake watch — the user asked to be told about new earthquakes of magnitude "
         f"{cfg['min_mag']:g} or more within {fmt_km(cfg['radius_km'], units)} of them"
         + (f", and of {cfg['global_min']:g} or more anywhere" if cfg["global_min"] else "")
         + ".] " + " | ".join(lines)
         + " — Tell the user in one or two short, calm sentences: the magnitude, how far and in "
           "which direction from them, and how long ago. This is a report published after the "
           "event, not a warning of one: do not predict aftershocks or further quakes. Mention "
           "a tsunami flag only if one is present.")


# ─────────────────────────────────────────────────────────────────────────────
# ISS reminders
# ─────────────────────────────────────────────────────────────────────────────

class _Reminders:
    def __init__(self):
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.thread: Optional[threading.Thread] = None
        self.next: Optional[dict] = None        # {"at", "pass", "lead", "repeat", "place"}


_rem = _Reminders()


def _next_visible(place: dict, after: float) -> Optional[dict]:
    found = iss_passes(place["lat"], place["lon"], days=10,
                       min_el=_num(_setting("pass_min_el", 10), 10), limit=1, start=after)
    return found[0] if found else None


def _reminder_loop(player) -> None:
    r = _rem
    while True:
        with r.lock:
            item = r.next
        if not item:
            return
        wait = item["at"] - time.time()
        if wait > 0:
            r.wake.wait(min(wait, 600))
            r.wake.clear()
            continue                              # re-read: it may have been cancelled or moved
        p = item["pass"]
        with r.lock:
            if r.next is not item:
                continue
        if p["end"] > time.time():
            facts = _clean(_pass_facts(p))
            _say(player, "[ISS reminder — the user asked to be told before the space station passes "
                         "overhead.] " + "; ".join(f"{k}: {v}" for k, v in facts.items())
                 + " — Tell the user in one or two short sentences where to look and when it "
                   "appears, how high it gets, and that it looks like a bright, steady, fast star.")
            _show(player, _draw_sky(p), f"✦ {_hm(p['start'])}", unasked=True)
        nxt = _next_visible(item["place"], p["end"] + 60) if item["repeat"] else None
        with r.lock:
            if r.next is item:
                r.next = dict(item, **{"pass": nxt, "at": nxt["start"] - item["lead"] * 60}) if nxt else None


# ─────────────────────────────────────────────────────────────────────────────
# Actions
# ─────────────────────────────────────────────────────────────────────────────

def _layer_names(value) -> set:
    if isinstance(value, str):
        value = re.split(r"[,\s]+", value)
    names = {str(v).strip().lower() for v in value or []}
    names = {{"disasters": "events", "earthquakes": "quakes", "planes": "aircraft",
              "flights": "aircraft", "aurorae": "aurora", "sats": "satellites",
              "satellite": "satellites", "city_lights": "lights", "night_lights": "lights"}.get(n, n)
             for n in names}
    return {n for n in names if n in LAYERS}


def _layer_changes(parameters: dict, current: set) -> set:
    """`layers` replaces the set; `show` / `hide` add to it and take from it."""
    out = set(current)
    if parameters.get("layers"):
        out = _layer_names(parameters["layers"]) | {"weather"}
    out |= _layer_names(parameters.get("show"))
    out -= _layer_names(parameters.get("hide"))
    return out


def _span_for(place: dict, named: bool, parameters: dict, default: float) -> float:
    if parameters.get("radius_km") not in (None, ""):
        return _num(parameters.get("radius_km"), default)
    if named and place.get("view_km"):
        return place["view_km"] * 1.15
    if named and place.get("extent_km"):                   # cached before view_km existed
        return max(1.0, min(250.0, place["extent_km"]) * 1.15)
    return default


_VIEW_HINT = ("In one or two short sentences in the user's language, say what is on screen now. "
              "The user can keep steering it by voice (closer, further, a direction, spin, back, "
              "satellite, another place) or move it with the mouse.")


def _answer(shown: str, facts: dict, hint: str = _VIEW_HINT) -> str:
    return _done(shown=shown, **facts) + "\n" + hint


def _globe(parameters: dict, player) -> str:
    target, named = _place(parameters)
    focus_iss = str(parameters.get("focus") or "").lower() == "iss"
    home = _home()
    span = max(MAP_SPAN, _num(parameters.get("radius_km"), 6371.0))
    center = (target["lat"], target["lon"]) if target else (20.0, 0.0)
    st = _new_state(center, span, place=target if named else home,
                    layers=_layer_changes(parameters, _enabled_layers()), focus_iss=focus_iss,
                    card_place=target if named else None)
    if focus_iss:
        s = iss_state()
        if s:
            st["center"] = (s["lat"], s["lon"])
            st["title"], st["place"] = "ISS", None
    shown, facts = _present(st, player)
    live = None
    if shown == "shown":
        if focus_iss and _num(parameters.get("live_minutes"), 0) > 0:
            live = _start_live(player, _num(parameters.get("live_minutes"), 0) * 60, "iss")
        elif _num(parameters.get("spin_seconds"), 0) > 0:
            live = _start_live(player, _num(parameters.get("spin_seconds"), 0), "spin")
    if named:
        facts["place"] = target["name"]
    if home:
        facts["at_user_now"] = "daylight" if sun_elevation(home["lat"], home["lon"], time.time()) > -0.8 else "night"
    facts["moving_for_seconds"] = live
    return _answer(shown, facts)


def _map(parameters: dict, player) -> str:
    place, named = _place(parameters)
    if not place:
        return _need_location("a map")
    span = min(MAP_SPAN - 1, max(MIN_SPAN, _span_for(place, named, parameters, 60.0)))
    style = str(parameters.get("style") or "").lower() or None
    current = (_state["now"] or {}).get("layers") or _enabled_layers()
    st = _new_state((place["lat"], place["lon"]), span, place=place, style=style,
                    layers=_layer_changes(parameters, current),
                    pins=[{"lat": place["lat"], "lon": place["lon"], "label": place["label"]}] if named else [],
                    card_place=place)
    shown, facts = _present(st, player)
    facts["place"] = place["name"]
    return _answer(shown, facts)


def _navigate(parameters: dict, player) -> str:
    """Move the view the user is looking at. Several moves in one call are
    applied in a fixed order: back or home, a place, a size, zoom, move, spin."""
    cur = _state["now"]
    home = _home()
    lv = _live_view(player, open_it=False)
    if lv is not None and cur is not None:
        cam = _on_live(lv, lambda w: w.camera())
        if cam:
            cur = dict(cur, center=(cam["lat"], cam["lon"]), span=cam["span"], style=cam["style"],
                       layers=set(cam["layers"]))
    if _flag(parameters.get("back")):
        if not _state["history"]:
            return _done(moved="nothing", reason="there is no earlier view to go back to")
        st = _state["history"].pop()
        shown, facts = _present(dict(st), player, remember=False)
        facts["moved"] = "back to the previous view"
        return _answer(shown, facts)
    if cur is None or _flag(parameters.get("home")):
        base = home or {"lat": 20.0, "lon": 0.0, "label": ""}
        span = 6371.0 if cur is None else min(cur["span"], 60.0)
        cur = _new_state((base["lat"], base["lon"]), span, place=home, card_place=home)
    st = dict(cur, layers=set(cur["layers"]), pins=list(cur.get("pins") or []),
              lines=list(cur.get("lines") or []))
    lat, lon = st["center"]
    moved = []

    spoken = str(parameters.get("place") or "").strip()
    if spoken:
        found = _resolve_location(spoken)
        if not found:
            return _failed(f"no place called '{spoken}' was found")
        lat, lon = found["lat"], found["lon"]
        st.update(place=found, card_place=found, focus_iss=False,
                  pins=[{"lat": lat, "lon": lon, "label": found["label"]}])
        if parameters.get("radius_km") in (None, "") and parameters.get("zoom") in (None, ""):
            st["span"] = _span_for(found, True, {}, st["span"])
        moved.append("flew to the place")
    if parameters.get("radius_km") not in (None, ""):
        st["span"] = _num(parameters.get("radius_km"), st["span"])
        moved.append("size set")
    zoom = str(parameters.get("zoom") or "").strip().lower()
    factor = max(1.05, min(1000.0, _num(parameters.get("zoom_factor"), 2.0)))
    if zoom in ("in", "closer"):
        st["span"] /= factor
        moved.append(f"zoomed in ×{factor:g}")
    elif zoom in ("out", "further", "farther"):
        st["span"] *= factor
        moved.append(f"zoomed out ×{factor:g}")
    direction = str(parameters.get("move") or "").strip().lower().replace("-", "").replace(" ", "")
    if direction in _DIRECTIONS:
        amount = max(0.05, min(3.0, _num(parameters.get("move_amount"), 0.5)))
        bearing = _DIRECTIONS[direction]
        # the picture is wider than it is tall, so a sideways step covers more ground
        km = amount * 2 * st["span"] * (1.6 if bearing in (90, 270) else 1.0)
        lat, lon = view.destination(lat, lon, bearing, km * 1000)
        st["focus_iss"] = False
        moved.append(f"moved {compass(bearing)} {fmt_km(km, _units())}")
    turning = parameters.get("rotate_degrees") not in (None, "") or _num(parameters.get("spin_seconds"), 0) > 0
    if turning and st["span"] < MAP_SPAN and parameters.get("zoom") in (None, ""):
        st["span"] = 6371.0                     # turning means the globe: a map cannot spin
        moved.append("switched to the globe")
    if parameters.get("rotate_degrees") not in (None, ""):
        deg = _num(parameters.get("rotate_degrees"), 0.0)
        lon = (lon + deg + 540.0) % 360.0 - 180.0
        st["focus_iss"] = False
        moved.append(f"rotated {deg:+g} deg")
    style = str(parameters.get("style") or "").lower()
    if style in ("dark", "satellite", "offline") and style != st["style"]:
        st["style"] = style
        moved.append(f"style {style}")
    layers = _layer_changes(parameters, st["layers"])
    if layers != st["layers"]:
        st["layers"] = layers
        moved.append("layers changed")
    st["span"] = max(MIN_SPAN, min(MAX_SPAN, st["span"]))
    st["center"] = (max(-85.0, min(85.0, lat)), (lon + 540.0) % 360.0 - 180.0)
    if not spoken and any(m.startswith(("moved", "rotated")) for m in moved):
        st["card_place"] = None                 # the card now follows the middle of the view
        st["place"] = None
    shown, facts = _present(st, player)
    spin = None
    if shown == "shown" and _num(parameters.get("spin_seconds"), 0) > 0 and st["span"] >= MAP_SPAN:
        spin = _start_live(player, _num(parameters.get("spin_seconds"), 0), "spin")
    facts.update(moved=", ".join(moved) or "redrawn", spinning_for_seconds=spin,
                 layers=", ".join(sorted(st["layers"] - {"weather"})))
    if st["span"] <= MIN_SPAN + 1e-6:
        facts["limit"] = "closest zoom reached"
    elif st["span"] >= MAX_SPAN - 1e-6:
        facts["limit"] = "furthest zoom reached"
    return _answer(shown, facts)


def _earthquakes(parameters: dict, player) -> str:
    units = _units()
    home = _home()
    scope = str(parameters.get("scope") or "near").lower()
    if scope == "world":
        min_mag = _num(parameters.get("min_magnitude"), _WORLD_MIN_MAG)
        # a week of M4.5+ worldwide is ~350 events — inside one request's limit
        days = max(0.1, min(7.0, _num(parameters.get("days"), 1)))
        quakes, sources, problem = fetch_quakes(None, None, None, min_mag, time.time() - days * 86400)
        if quakes is None:
            return _failed(f"no earthquake service answered ({problem})")
        biggest = max(quakes, key=lambda q: q["mag"] or 0, default=None)
        center = (biggest["lat"], biggest["lon"]) if biggest else \
            ((home or {}).get("lat", 20.0), (home or {}).get("lon", 0.0))
        st = _new_state(center, 6371.0, layers={"quakes"}, title=f"{len(quakes)} · M≥{min_mag:g}")
        shown, _ = _present(st, player, preset={"quakes": quakes}, focus_ref=biggest,
                            title=f"◉ {len(quakes)} · M≥{min_mag:g}")
        _panel(player, f"◉ M≥{min_mag:g} · {fmt_ago(days * 86400)}",
               "\n\n".join(_quake_line(q, units, home) for q in
                           sorted(quakes, key=lambda q: -(q["mag"] or 0))[:10]) or "—")
        top = sorted(quakes, key=lambda q: -(q["mag"] or 0))[:5]
        return (_done(scope="world", min_magnitude=min_mag, period=fmt_ago(days * 86400), count=len(quakes),
                      strongest=[f"M{q['mag']} {q['region']} ({fmt_ago(time.time() - q['time'])} ago)"
                                 for q in top] or None,
                      tsunami_flags=sum(1 for q in quakes if q.get("tsunami")) or None,
                      shown=shown, sources="+".join(sources), problem=problem or None)
                + "\nSummarise in one or two short sentences in the user's language; the list is "
                  "on screen. Never predict earthquakes.")

    place, named = _place(parameters)
    if not place:
        return _need_location("'earthquakes near me'")
    if parameters.get("radius_km") not in (None, ""):
        radius = max(10.0, min(5000.0, _num(parameters.get("radius_km"), 500)))
    elif named:
        radius = max(100.0, min(3000.0, (place.get("view_km") or place.get("extent_km") or 100.0) * 1.2))
    else:
        radius = _num(_setting("quake_radius_km", 500), 500)
    min_mag = _num(parameters.get("min_magnitude"), 2.5)
    days = max(0.1, min(30.0, _num(parameters.get("days"), 7)))
    quakes, sources, problem = fetch_quakes(place["lat"], place["lon"], radius, min_mag,
                                            time.time() - days * 86400)
    if quakes is None:
        return _failed(f"no earthquake service answered ({problem})")
    day_ago = time.time() - 86400
    latest = quakes[0] if quakes else None
    biggest = max(quakes, key=lambda q: q["mag"] or 0, default=None)
    nearest = min(quakes, key=lambda q: distance_km(place["lat"], place["lon"], q["lat"], q["lon"]),
                  default=None)
    st = _new_state((place["lat"], place["lon"]), radius * 1.1, place=place, radius_m=radius * 1000,
                    layers={"quakes", "events", "weather"}, card_place=place if named else None,
                    pins=[{"lat": place["lat"], "lon": place["lon"], "label": place["label"]}] if named else [])
    shown, _ = _present(st, player, preset={"quakes": quakes},
                        title=f"◉ {len(quakes)} · {place.get('label') or ''}")
    _panel(player, f"◉ {len(quakes)} · {fmt_km(radius, units)} · {fmt_ago(days * 86400)}",
           "\n\n".join(_quake_line(q, units, place) for q in quakes[:10]) or "—")
    of = "place" if named else "user"

    def brief(q):
        return "; ".join(f"{k}: {v}" for k, v in _clean(_quake_facts(q, units, place, of)).items()) if q else None
    return (_done(place=place["name"], radius=fmt_km(radius, units), min_magnitude=min_mag,
                  period=fmt_ago(days * 86400), count=len(quakes),
                  count_last_24h=sum(1 for q in quakes if q["time"] >= day_ago),
                  latest=brief(latest), strongest=brief(biggest) if biggest is not latest else None,
                  nearest=brief(nearest) if nearest not in (latest, biggest) else None,
                  shown=shown, sources="+".join(sources), problem=problem or None)
            + "\nAnswer in one or two short sentences in the user's language. If there were none, "
              "say so plainly. Never predict earthquakes.")


def _disasters(parameters: dict, player) -> str:
    units = _units()
    events = _events_feed.get(25.0)
    if events is None:
        return _failed("the disaster feeds (GDACS, NASA EONET) are not answering")
    kinds = parameters.get("kinds") or parameters.get("kind")
    if isinstance(kinds, str):
        kinds = re.split(r"[,\s]+", kinds)
    aliases = {"fire": "wildfire", "fires": "wildfire", "wildfires": "wildfire", "hurricane": "cyclone",
               "typhoon": "cyclone", "cyclones": "cyclone", "floods": "flood", "volcanoes": "volcano",
               "storms": "storm", "droughts": "drought", "iceberg": "ice", "icebergs": "ice"}
    wanted = {aliases.get(str(k).strip().lower(), str(k).strip().lower()) for k in kinds or [] if str(k).strip()}
    chosen = [e for e in events if not wanted or e["kind"] in wanted]
    place, named = _place(parameters)
    if str(parameters.get("scope") or "").lower() == "near" or named:
        if not place:
            return _need_location("disasters near the user")
        radius = max(500.0, _span_for(place, named, parameters, 1500.0))
        chosen = [e for e in chosen if distance_km(place["lat"], place["lon"], e["lat"], e["lon"]) <= radius]
        ref, of = place, ("place" if named else "user")
        st = _new_state((place["lat"], place["lon"]), max(radius * 1.1, 50.0), place=place,
                        layers={"events", "quakes", "weather"}, card_place=place if named else None)
    else:
        ref, of = _home(), "user"
        top = max(chosen, key=lambda e: e["rank"], default=None)
        center = (top["lat"], top["lon"]) if top else ((ref or {}).get("lat", 20.0), (ref or {}).get("lon", 0.0))
        st = _new_state(center, 6371.0, layers={"events"})
    chosen.sort(key=lambda e: (-e["rank"], -(e.get("since") or 0)))
    shown, _ = _present(st, player, preset={"events": chosen}, title=f"◆ {len(chosen)}")
    _panel(player, f"◆ {len(chosen)}", "\n\n".join(_event_line(e, units, ref) for e in chosen[:12]) or "—")
    counts: dict = {}
    for e in chosen:
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    listed = ["; ".join(f"{k}: {v}" for k, v in _clean(_event_facts(e, units, ref, of)).items())
              for e in chosen[:6]]
    return (_done(count=len(chosen), by_type=", ".join(f"{k} {n}" for k, n in sorted(counts.items())) or None,
                  most_serious=listed or None, shown=shown,
                  red_alerts=sum(1 for e in chosen if e["level"] == "red"),
                  orange_alerts=sum(1 for e in chosen if e["level"] == "orange"),
                  sources="GDACS (official alert levels) + NASA EONET")
            + "\nSummarise in two short sentences in the user's language: what is happening and "
              "where, the most serious first. These are reports of ongoing events, not forecasts.")


def flight_hours(km: float) -> float:
    """A direct flight's time: cruise plus climb and descent."""
    return km / 830.0 + 0.5


def _hm_text(hours: float) -> str:
    return f"{int(hours)} h {int((hours % 1) * 60):02d} min"


def _route(parameters: dict, player) -> str:
    units = _units()
    dest = str(parameters.get("to") or parameters.get("place") or "").strip()
    if not dest:
        return _ask("which place should the route go to?", reason="no destination named")
    b = _resolve_location(dest)
    if not b:
        return _failed(f"no place called '{dest}' was found")
    a, _ = _place(parameters, "from")
    if not a:
        return _need_location("a route from the user's location")
    d = distance_km(a["lat"], a["lon"], b["lat"], b["lon"])
    brg = bearing_deg(a["lat"], a["lon"], b["lat"], b["lon"])
    path = view.great_circle((a["lat"], a["lon"]), (b["lat"], b["lon"]), max(40, int(d / 40)))
    mid = path[len(path) // 2]
    span = max(40.0, d * 0.62)
    if span >= MAP_SPAN:
        span = 6371.0 if d < 12000 else 9000.0          # the whole route on one side of the globe
    with ThreadPoolExecutor(max_workers=2) as pool:
        fa, fb = pool.submit(weather, a["lat"], a["lon"]), pool.submit(weather, b["lat"], b["lon"])
        wa, wb = fa.result(), fb.result()
    hours = flight_hours(d)
    card = [("big", "#eaf6ff", fmt_km(d, units)),
            ("mid", None, f"✈ {int(hours)} h {int((hours % 1) * 60):02d} min"),
            ("small", None, f"{arrow(brg)} {brg:.0f}°")]
    if wa and wb:
        card += [("small", None, f"Δ {(wb['offset_s'] - wa['offset_s']) / 3600:+g} h"),
                 ("small", None, f"{b['label'][:24]}  {_place_time(wb['offset_s'])}  "
                                 f"{wb['symbol']} {fmt_temp(wb['temp'], units)}")]
    st = _new_state(mid, span, lines=[path], layers={"weather"} if span < MAP_SPAN else {"aurora"},
                    pins=[{"lat": a["lat"], "lon": a["lon"], "label": a["label"]},
                          {"lat": b["lat"], "lon": b["lon"], "label": b["label"]}],
                    place={"label": f"{a['label']} → {b['label']}"}, card=card)
    shown, _ = _present(st, player, title=f"⊕ {a['label']} → {b['label']}")
    facts = {"from": a["name"], "to": b["name"], "great_circle_distance": fmt_km(d, units),
             "initial_heading": f"{compass(brg)} ({brg:.0f} deg)",
             "direct_flight_estimate": f"{int(hours)} h {int((hours % 1) * 60):02d} min "
                                       f"(non-stop, typical airliner)",
             "shown": shown}
    if wa and wb:
        facts.update(time_difference=f"{(wb['offset_s'] - wa['offset_s']) / 3600:+g} h",
                     local_time_at_destination=_place_time(wb["offset_s"]),
                     weather_at_destination=f"{wb['sky']}, {fmt_temp(wb['temp'], units)}")
    return _done(**facts) + "\nAnswer in one or two short sentences in the user's language."


def _aurora(parameters: dict, player) -> str:
    place, _ = _place(parameters)
    kp = _kp_feed.get(10.0)
    grid = _aurora_feed.get(20.0)
    if grid is None:
        return _failed("NOAA's aurora forecast is not answering")
    facts: dict = {"kp_now": round(kp["kp"], 1) if kp and kp.get("kp") is not None else None,
                   "kp_max_next_36h": kp.get("max_next_36h") if kp else None,
                   "forecast_for": grid["time"], "source": "NOAA SWPC OVATION"}
    if place:
        g = grid["grid"]

        def at(lat):
            return float(view._sample_grid(g, np.array([lat]), np.array([place["lon"]]))[0])
        pole = 1.0 if place["lat"] >= 0 else -1.0
        # an aurora up to ~1000 km poleward still shows low on the horizon
        horizon = max(at(max(-90.0, min(90.0, place["lat"] + pole * k))) for k in range(0, 10))
        facts.update(place=place["name"], probability_overhead=f"{at(place['lat']):.0f} %",
                     probability_on_poleward_horizon=f"{horizon:.0f} %",
                     sky_dark_now=sun_elevation(place["lat"], place["lon"], time.time()) < -12)
    center = (65.0 if not place or place["lat"] >= 0 else -65.0, place["lon"] if place else 0.0)
    st = _new_state(center, 7000.0, layers={"aurora"}, place=place, title="aurora")
    shown, _ = _present(st, player, title="⊕ ✧")
    facts["shown"] = shown
    return _done(**facts) + ("\nAnswer in one or two short sentences in the user's language: the "
                             "chance of seeing it from where they are, and whether the sky is dark.")


def _quake_watch(parameters: dict, player) -> str:
    units = _units()
    place, _ = _place(parameters)
    if not place:
        return _need_location("the earthquake watch")
    radius = max(10.0, min(5000.0, _num(parameters.get("radius_km"),
                                        _num(_setting("quake_radius_km", 500), 500))))
    min_mag = max(1.0, min(9.0, _num(parameters.get("min_magnitude"),
                                     _num(_setting("quake_min_mag", 4), 4))))
    g = parameters.get("global_min_magnitude")
    if g in (None, ""):
        g = _setting("quake_global", "off")
    global_min = None if str(g).strip().lower() in ("off", "0", "none", "") else \
        max(5.0, min(9.0, _num(g, 6.5)))
    interval = max(_MIN_WATCH_INTERVAL, min(900.0, _num(parameters.get("interval_seconds"),
                                                        _num(_setting("quake_interval", 60), 60))))
    minutes = _num(parameters.get("duration_minutes"), 0)
    cfg = {"lat": place["lat"], "lon": place["lon"], "label": place.get("label") or "",
           "radius_km": radius, "min_mag": min_mag, "global_min": global_min, "interval": interval,
           "until": time.time() + minutes * 60 if minutes > 0 else 0.0, "started": time.time()}
    with _watch.lock:
        if _watch.running():
            _watch.stop.set()
            _watch.thread.join(timeout=2)
        _watch.stop = threading.Event()
        _watch.config = cfg
        _watch.alerted.clear()
        _watch.spoken.clear()
        _watch.polls = _watch.failures = 0
        _watch.last_alert = None
        _watch.thread = threading.Thread(target=_watch_loop, args=(player,), daemon=True,
                                         name="planet-quake-watch")
        _watch.thread.start()
    _log(player, f"Earthquake watch on — M≥{min_mag:g} within {fmt_km(radius, units)}, "
                 f"every {interval:.0f} s.")
    return _done(watch="started", location=place["name"], radius=fmt_km(radius, units),
                 min_magnitude=min_mag, also_worldwide_from=global_min,
                 check_every=f"{interval:.0f} s", for_minutes=int(minutes) if minutes > 0 else None,
                 until_stopped=True if minutes <= 0 else None,
                 note="reports arrive minutes after a quake — this is not an early-warning system")


def _stop_quake_watch(player) -> str:
    with _watch.lock:
        was = _watch.running()
        _watch.stop.set()
    if not was:
        return _done(watch="was_not_running")
    _log(player, "Earthquake watch off.")
    return _done(watch="stopped", checks_done=_watch.polls)


def _iss(parameters: dict, player) -> str:
    units = _units()
    state = iss_state(tracks=True)
    if not state:
        return _failed("the ISS position could not be fetched (no orbit elements and no position service)")
    home = _home()
    current = (_state["now"] or {}).get("layers") or _enabled_layers()
    st = _new_state((state["lat"], state["lon"]), 6371.0, focus_iss=True, title="ISS",
                    layers=set(current) | {"iss"})
    shown, _ = _present(st, player, title="✦ ISS")
    live = _start_live(player, _num(parameters.get("live_minutes"), 0) * 60, "iss") if shown == "shown" else None
    facts = {"over_country": _country_below(state["lat"], state["lon"]),
             "position": f"{state['lat']:.2f}, {state['lon']:.2f}",
             "altitude": fmt_km(state["alt_km"], units), "speed": fmt_speed(state["speed_kmh"], units),
             "in_sunlight": state["sunlit"], "in_earth_shadow": not state["sunlit"],
             "shown": shown, "following_for_seconds": live, "source": state["source"]}
    if facts["over_country"] is None:
        facts["over_open_water"] = True
    if home:
        d = distance_km(home["lat"], home["lon"], state["lat"], state["lon"])
        facts["distance_from_user_ground"] = fmt_km(d, units)
        facts["direction_from_user"] = compass(bearing_deg(home["lat"], home["lon"], state["lat"], state["lon"]))
        prop = _propagate(np.array([time.time()]))
        if prop is not None:
            e, n, u = _enu(prop["ecef"] - _observer(home["lat"], home["lon"]), home["lat"], home["lon"])
            el = float(np.degrees(np.arctan2(u, np.hypot(e, n)))[0])
            dark = sun_elevation(home["lat"], home["lon"], time.time()) < -6
            facts["above_user_horizon"] = el > 0
            facts["visible_from_user_now"] = el > 10 and state["sunlit"] and dark
    return (_done(**facts) + "\nAnswer in one or two short sentences in the user's language (name "
            "the ocean from the coordinates when it is over open water).")


def _iss_passes(parameters: dict, player) -> str:
    if not _sgp4_ok():
        return _failed(f"pass predictions need the 'sgp4' library, which is not installed. Tell the "
                       f"user to run: pip install sgp4 — the exact command for the Python running "
                       f"the assistant is: {_install_command()} (no restart needed)")
    place, _ = _place(parameters)
    if not place:
        return _need_location("ISS passes")
    days = max(1.0, min(10.0, _num(parameters.get("days"), 3)))
    all_passes = _flag(parameters.get("all_passes"))
    min_el = _num(_setting("pass_min_el", 10), 10)
    passes = iss_passes(place["lat"], place["lon"], days=days, min_el=min_el,
                        visible_only=not all_passes, limit=10)
    tle = _tle() or {}
    age_h = (time.time() - (tle.get("epoch") or time.time())) / 3600
    if not passes:
        return (_done(place=place["name"], days=int(days), visible_passes=0,
                      note="none where the ISS is sunlit while the sky is dark — this happens for "
                           "stretches of days; try more days")
                + "\nSay so in one short sentence in the user's language.")
    shown = _show(player, _draw_sky(passes[0]), f"✦ {_hm(passes[0]['start'])}")
    _panel(player, f"✦ ISS · {place.get('label') or ''}", "\n\n".join(_pass_line(p) for p in passes))
    first = _clean(_pass_facts(passes[0]))
    others = [f"{_local(p['start']):%Y-%m-%d} {_hm(p['start'])}, {p['peak_el']:.0f} deg up"
              for p in passes[1:6]]
    return (_done(place=place["name"], next_pass="; ".join(f"{k}: {v}" for k, v in first.items()),
                  later_passes=others or None, count=len(passes), days=int(days), shown=shown,
                  times_are="the computer's local time",
                  elements_age_hours=round(age_h) if age_h > 48 else None)
            + "\nAnswer in two short sentences in the user's language: when and where to look for "
              "the next one, and how many more there are. The sky chart is on screen.")


def _iss_remind(parameters: dict, player) -> str:
    if not _sgp4_ok():
        return _failed(f"the reminder needs pass predictions, which need the 'sgp4' library. Tell "
                       f"the user to run: pip install sgp4 — exactly: {_install_command()}")
    place, _ = _place(parameters)
    if not place:
        return _need_location("the ISS reminder")
    lead = max(1.0, min(60.0, _num(parameters.get("lead_minutes"),
                                   _num(_setting("remind_minutes", 5), 5))))
    repeat = _flag(parameters.get("repeat"))
    p = _next_visible(place, time.time() + lead * 60)
    if not p:
        return _done(reminder="not_set", reason="no visible pass in the next 10 days")
    with _rem.lock:
        _rem.next = {"at": p["start"] - lead * 60, "pass": p, "lead": lead, "repeat": repeat,
                     "place": place}
        if not (_rem.thread and _rem.thread.is_alive()):
            _rem.thread = threading.Thread(target=_reminder_loop, args=(player,), daemon=True,
                                           name="planet-iss-reminder")
            _rem.thread.start()
    _rem.wake.set()
    _log(player, f"ISS reminder set for {_hm(p['start'] - lead * 60)}.")
    return _done(reminder="set", remind_at=_iso(p["start"] - lead * 60),
                 lead=f"{lead:.0f} min", every_visible_pass=repeat or None,
                 next_pass="; ".join(f"{k}: {v}" for k, v in _clean(_pass_facts(p)).items()),
                 note="kept while the assistant is running")


def _cancel_reminders(player) -> str:
    with _rem.lock:
        had = _rem.next is not None
        _rem.next = None
    _rem.wake.set()
    if had:
        _log(player, "ISS reminder cancelled.")
    return _done(reminder="cancelled" if had else "none_was_set")


def _satellites(parameters: dict, player) -> str:
    """Every satellite in orbit on the globe; a name, a NORAD number or a
    constellation picks one object or one family."""
    if not _sgp4_ok():
        return _failed(f"satellites need the 'sgp4' library, which is not installed. Tell the user to "
                       f"run: {_install_command()} (no restart needed)")
    if _flag(parameters.get("clear")):
        lv = _live_view(player, open_it=False)
        if lv is not None:
            _on_live(lv, lambda w: (w.layers.discard("satellites"), w.clear_selection(), w.update()))
        return _done(satellites="hidden")
    cat = satellites()
    if not cat:
        return _failed("the satellite catalogue could not be fetched (CelesTrak and SatNOGS); try again later")
    query = str(parameters.get("query") or parameters.get("place") or "").strip()
    index, family = find_satellite(query) if query else (None, None)
    if query and index is None and family is None:
        return _failed(f"no satellite or constellation called '{query}' is in the catalogue",
                       catalogue_size=len(cat["names"]),
                       retry="the catalogue uses official short names (Hubble is 'HST'); call again "
                             "with the official name or the NORAD catalogue number if you know it")
    lv = _live_view(player)
    if lv is None:
        return _failed("satellites are shown on the live globe only, and it cannot open here "
                       "(still pictures are chosen in the settings, or there is no graphics support)")
    _on_live(lv, lambda w: w.show_satellites(family, index))
    facts: dict = {"shown": "live", "census": satellite_census(family),
                   "colours": "light blue LEO, yellow MEO, pink GEO, green HEO; dim = in Earth's shadow",
                   "data": "CelesTrak active catalogue" if len(cat["names"]) > 5000 else "SatNOGS"}
    if family:
        facts["constellation"] = family
    if index is not None:
        info = satellite_info(index) or {}
        units = _units()
        facts["satellite"] = _clean({
            "name": info.get("name"), "norad": info.get("norad"), "launched": info.get("launched"),
            "orbit": info.get("regime"), "altitude": fmt_km(info.get("alt_km"), units),
            "speed": fmt_speed(info.get("speed_kmh") or 0.0, units),
            "period_minutes": round(info.get("period_min") or 0.0, 1),
            "inclination_deg": round(info.get("inclination") or 0.0, 1),
            "over": f"{info.get('lat', 0):.1f}, {info.get('lon', 0):.1f}",
            "in_sunlight": info.get("sunlit")})
    return (_done(**facts) + "\nIn one or two short sentences in the user's language, say what is on "
            "screen. The user can hover a point for its name and click it for its orbit.")


def _country(parameters: dict, player) -> str:
    """Select a country on the view: lit up, outlined, its flag and facts."""
    lv = _live_view(player, open_it=False)
    if _flag(parameters.get("clear")):
        if lv is not None:
            _on_live(lv, lambda w: w.clear_selection())
        return _done(selection="cleared")
    spoken = str(parameters.get("place") or "").strip()
    found = None
    view.country_index()
    if spoken:
        place = _resolve_location(spoken)
        if not place:
            return _failed(f"no place called '{spoken}' was found")
        found = view.country_at(place["lat"], place["lon"])
    elif lv is not None:
        found = _on_live(lv, lambda w: w.sel_country or view.country_at(w.lat, w.lon))
    if not found:
        return _failed("no country there (open sea, or the country outlines could not be loaded)")
    card = country_card(found)
    lv = _live_view(player)
    if lv is not None:
        def select(w):
            w.select_country(found)
            w.country_info = card
            w.flag = None
            if card.get("flag"):
                from core.qt.QtGui import QImage
                img = QImage.fromData(card["flag"])
                w.flag = None if img.isNull() else img
        _on_live(lv, select)
    return (_done(shown="live" if lv is not None else "none", **_clean(card["facts"]))
            + "\nIn two short sentences in the user's language, say the most interesting of these "
              "facts. The country is lit up on the globe with its flag and card.")


def _hands(parameters: dict, player) -> str:
    """Move the live view by hand through the camera (or stop it)."""
    on = not (str(parameters.get("on")).lower() in ("false", "0", "off", "no") or _flag(parameters.get("clear")))
    lv = _live_view(player, open_it=on)
    if lv is None:
        if not on:
            return _done(hands="off")
        return _failed("hand control needs the live globe, and it cannot open here (still pictures are "
                       "chosen in the settings, or there is no graphics support)")
    ok, why = _on_live(lv, lambda w: w.set_hands(on, _PROVIDER.hands_preview()))
    if not on:
        return _done(hands="off")
    if not ok:
        return _failed(f"hand control could not start: {why}")
    return (_done(hands="on", how=["point: look around (countries light up)", "pinch and move: turn the planet",
                                   "pinch with both hands, pull apart or together: zoom",
                                   "quick pinch: select (country, satellite, quake)",
                                   "pinch and hold still: drop a pin; two pins show the route, distance and "
                                   "flight time", "fist: clear"])
            + "\nIn one or two short sentences in the user's language, say it is on and the two most "
              "useful moves. The same list is on screen for a few seconds.")


def _close(player) -> str:
    lv = _live_view(player, open_it=False)
    if lv is not None:
        _on_live(lv, lambda w: w.close_view())
        return _done(closed="live view")
    if player is not None and callable(getattr(player, "stop_video", None)) and \
            callable(getattr(player, "video_is_playing", None)) and player.video_is_playing():
        player.stop_video()
        return _done(closed="picture")
    return _done(closed="nothing was open")


def _status() -> str:
    units = _units()
    facts: dict = {"quake_watch": "on" if _watch.running() else "off"}
    if _watch.running():
        cfg = _watch.config
        facts.update(watch_radius=fmt_km(cfg["radius_km"], units), watch_min_magnitude=cfg["min_mag"],
                     watch_worldwide_from=cfg["global_min"], watch_checks=_watch.polls,
                     watch_problem=_watch.last_error or None,
                     minutes_left=int((cfg["until"] - time.time()) / 60) if cfg["until"] else None,
                     last_alert=(f"M{_watch.last_alert['mag']} {_watch.last_alert['region']}"
                                 if _watch.last_alert else None))
    with _rem.lock:
        item = _rem.next
    facts["iss_reminder"] = _iso(item["at"]) if item else "none"
    if item:
        facts["reminder_repeats"] = item["repeat"] or None
    st = _state["now"]
    if st:
        facts["current_view"] = (f"{'globe' if st['span'] >= MAP_SPAN else 'map'} at "
                                 f"{st['center'][0]:.2f}, {st['center'][1]:.2f}, "
                                 f"{fmt_km(st['span'] * 2, units)} high")
        facts["layers"] = ", ".join(sorted(st["layers"] - {"weather"}))
    facts["orbit_library"] = "installed" if _sgp4_ok() else f"missing — {_install_command()}"
    return _done(**facts)


_ACTIONS = ("globe", "map", "navigate", "earthquakes", "disasters", "route", "aurora",
            "quake_watch", "stop_quake_watch", "iss", "iss_passes", "iss_remind",
            "cancel_reminders", "satellites", "country", "hands", "close", "status")


def run(parameters: dict, player=None, session_memory=None) -> str:
    parameters = parameters if isinstance(parameters, dict) else {}
    action = str(parameters.get("action") or "globe").strip().lower()
    if action not in _ACTIONS:
        import difflib
        close = difflib.get_close_matches(action, _ACTIONS, n=1, cutoff=0.6)
        action = close[0] if close else "globe"
    # the slow feeds start loading on first use, so they are ready when asked for
    _events_feed.get(0.0)
    _aurora_feed.get(0.0)
    handlers = {"globe": _globe, "map": _map, "navigate": _navigate, "earthquakes": _earthquakes,
                "disasters": _disasters, "route": _route, "aurora": _aurora,
                "quake_watch": _quake_watch, "iss": _iss, "iss_passes": _iss_passes,
                "iss_remind": _iss_remind, "satellites": _satellites, "country": _country,
                "hands": _hands}
    try:
        if action in handlers:
            return handlers[action](parameters, player)
        if action == "stop_quake_watch":
            return _stop_quake_watch(player)
        if action == "cancel_reminders":
            return _cancel_reminders(player)
        if action == "close":
            return _close(player)
        return _status()
    except Exception as exc:
        _log(player, f"Planet watch failed: {type(exc).__name__}: {exc}")
        return _failed(f"{type(exc).__name__}: {exc}")


PLUGIN = {
    # For the plugin manager (core/plugin_loader): never sent to a model.
    "level": "advanced",
    "label": "Planet watch (globe)",
    "summary": "A live globe with earthquakes, disasters, weather and satellites.",
    "setup": [
        "Say: \"Show me the planet\", \"Any earthquakes near me?\" or \"When does the space station pass?\"",
        "In these settings: your location. The live, movable globe needs a graphics card; still pictures work everywhere.",
    ],
    "name": "planet_watch",
    "description": (
        "The planet on the HUD, steered by voice: a 3-D globe lit by the real Sun that can be spun "
        "and zoomed into, continuing as a map down to street level (dark or satellite), with "
        "earthquakes (EMSC+USGS), current disasters (GDACS alert levels + NASA EONET), live "
        "aircraft on close-up maps, the aurora, local time and weather of the place shown, and the "
        "ISS. No account needed. Use in ANY language whenever the user asks to see the Earth, the "
        "world, a globe, a place or a map; to move what is on screen; about earthquakes, "
        "disasters, cyclones, floods, volcanoes, wildfires, the northern or southern lights, the "
        "distance or route between places, or the ISS / space station. "
        "Actions: 'globe' (default) — the globe on the user, on 'place', or on the ISS with focus "
        "'iss'; 'map' — a map of 'place' or the user's area (radius_km, style); 'navigate' — MOVE "
        "THE VIEW ALREADY ON SCREEN; use it for every relative request after a globe or map is "
        "shown: zoom in/out → zoom 'in'|'out' (zoom_factor, default 2); a direction → move "
        "n|ne|e|se|s|sw|w|nw|up|down|left|right (move_amount = fraction of the view, default 0.5); "
        "turning the globe → rotate_degrees (+ east) or spin_seconds for a slow turn; another "
        "place → place; an exact size → radius_km; the previous view → back true; the user's own "
        "location → home true; style dark|satellite|offline; layers → show / hide with quakes, "
        "events, aircraft, iss, aurora. 'earthquakes' — scope near (default) or world, "
        "min_magnitude, days, radius_km; 'disasters' — scope world (default) or near / 'place', "
        "optional kinds (cyclone, flood, volcano, wildfire, drought, storm, ice); 'route' — from "
        "(default the user) to 'to': distance, flight time, time difference, drawn on the globe or "
        "map; 'aurora' — chance of seeing it; 'quake_watch' — background alert (radius_km, "
        "min_magnitude, global_min_magnitude, duration_minutes); 'stop_quake_watch'; 'iss' — where "
        "it is now (live_minutes follows it); 'iss_passes' — naked-eye passes over the next 'days' "
        "with a sky chart; 'iss_remind' — speak lead_minutes before the next visible pass (repeat "
        "for every one); 'cancel_reminders'; 'satellites' — every satellite in orbit (~17 000) "
        "moving live on the globe, or one object / constellation by 'query' (a name like Hubble, a "
        "NORAD number, or Starlink, GPS, OneWeb...), clear true hides them; 'country' — light up "
        "and select the country of 'place' (or the one on screen) with its flag and facts: capital, "
        "population, area, currency, languages, local time; clear true lets go; 'hands' — move the "
        "globe by hand through the camera (pinch to turn, two hands to zoom, quick pinch selects, held "
        "pinch drops pins: two pins give the route), on false stops it; 'close' — close the "
        "globe or map; 'status'. City lights glow on the night side (layer lights). The view is "
        "live: the user can also drag, zoom and click it by hand, and 'navigate' continues from "
        "wherever they left it. Earthquake and disaster reports come after "
        "the fact: never present them as warnings and never predict them. "
        "Answer briefly from the facts returned."
    ),
    # The brief is the ONLY thing the model reads about this feature (it sits
    # behind use_feature), so everything the user may ask of a view already on
    # screen is named here: the style, the layers, closing it.
    "brief": "Earth on the HUD, steered by voice: globe or street map, dark or satellite view, "
             "zoom/pan/spin, layers (quakes, disasters, aircraft, aurora, ISS, satellites, city "
             "lights), every satellite in orbit or one by name, select a country (flag, facts), "
             "hand control through the camera, "
             "place weather, routes, ISS passes, quake alerts, close.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": list(_ACTIONS),
                       "description": "globe (default), map, navigate, earthquakes, disasters, route, "
                                      "aurora, quake_watch, stop_quake_watch, iss, iss_passes, "
                                      "iss_remind, cancel_reminders, satellites, country, hands, close or status."},
            "on": {"type": "BOOLEAN", "description": "hands: true starts (default), false stops."},
            "query": {"type": "STRING",
                      "description": "satellites: a satellite name, NORAD number or constellation; "
                                     "omit for all."},
            "clear": {"type": "BOOLEAN",
                      "description": "satellites: hide them; country: let the selection go; hands: stop."},
            "place": {"type": "STRING",
                      "description": "A place the user named, in their own words; omit to use "
                                     "their saved location (navigate: fly there)."},
            "from": {"type": "STRING", "description": "route: start place; omit for the user."},
            "to": {"type": "STRING", "description": "route: destination place."},
            "focus": {"type": "STRING", "enum": ["user", "iss"],
                      "description": "globe: centre on the user (default) or on the ISS."},
            "zoom": {"type": "STRING", "enum": ["in", "out"], "description": "navigate: zoom."},
            "zoom_factor": {"type": "NUMBER", "description": "navigate: how much (default 2)."},
            "move": {"type": "STRING",
                     "enum": ["n", "ne", "e", "se", "s", "sw", "w", "nw", "up", "down", "left", "right"],
                     "description": "navigate: pan the view."},
            "move_amount": {"type": "NUMBER",
                            "description": "navigate: pan distance as a fraction of the view (0.5)."},
            "rotate_degrees": {"type": "NUMBER",
                               "description": "navigate: turn the globe east (+) or west (-)."},
            "spin_seconds": {"type": "NUMBER",
                             "description": "globe / navigate: keep the globe turning this long."},
            "back": {"type": "BOOLEAN", "description": "navigate: return to the previous view."},
            "home": {"type": "BOOLEAN", "description": "navigate: go to the user's location."},
            "radius_km": {"type": "NUMBER",
                          "description": "Area radius in km (map, navigate, earthquakes, "
                                         "disasters, quake_watch)."},
            "style": {"type": "STRING", "enum": ["dark", "satellite", "offline"],
                      "description": "map / navigate: basemap."},
            "show": {"type": "ARRAY", "items": {"type": "STRING"},
                     "description": "Layers to add: quakes, events, aircraft, iss, aurora, satellites, lights."},
            "hide": {"type": "ARRAY", "items": {"type": "STRING"},
                     "description": "Layers to remove."},
            "scope": {"type": "STRING", "enum": ["near", "world"],
                      "description": "earthquakes / disasters: around the user or place, or worldwide."},
            "kinds": {"type": "ARRAY", "items": {"type": "STRING"},
                      "description": "disasters: only these kinds."},
            "min_magnitude": {"type": "NUMBER",
                              "description": "earthquakes / quake_watch: smallest magnitude."},
            "global_min_magnitude": {"type": "NUMBER",
                                     "description": "quake_watch: also alert for quakes anywhere "
                                                    "from this magnitude."},
            "days": {"type": "NUMBER",
                     "description": "earthquakes: how many days back; iss_passes: days ahead."},
            "duration_minutes": {"type": "NUMBER",
                                 "description": "quake_watch: stop after this many minutes."},
            "interval_seconds": {"type": "NUMBER",
                                 "description": "quake_watch: seconds between checks (60-900)."},
            "live_minutes": {"type": "NUMBER",
                             "description": "iss / globe with focus iss: keep following it this long."},
            "all_passes": {"type": "BOOLEAN",
                           "description": "iss_passes: include passes in daylight (not visible)."},
            "lead_minutes": {"type": "NUMBER",
                             "description": "iss_remind: how many minutes before the pass."},
            "repeat": {"type": "BOOLEAN",
                       "description": "iss_remind: remind before every visible pass."},
        },
        "required": [],
    },
}
