"""actions/world_time.py — exact local time and offset for any city/country."""
from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

_ALIASES = {
    "tokyo": "Asia/Tokyo",
    "japan": "Asia/Tokyo",
    "london": "Europe/London",
    "uk": "Europe/London",
    "paris": "Europe/Paris",
    "france": "Europe/Paris",
    "berlin": "Europe/Berlin",
    "germany": "Europe/Berlin",
    "madrid": "Europe/Madrid",
    "rome": "Europe/Rome",
    "amsterdam": "Europe/Amsterdam",
    "istanbul": "Europe/Istanbul",
    "turkey": "Europe/Istanbul",
    "dubai": "Asia/Dubai",
    "mumbai": "Asia/Kolkata",
    "delhi": "Asia/Kolkata",
    "india": "Asia/Kolkata",
    "bengaluru": "Asia/Kolkata",
    "bangalore": "Asia/Kolkata",
    "singapore": "Asia/Singapore",
    "seoul": "Asia/Seoul",
    "beijing": "Asia/Shanghai",
    "shanghai": "Asia/Shanghai",
    "hong kong": "Asia/Hong_Kong",
    "sydney": "Australia/Sydney",
    "melbourne": "Australia/Melbourne",
    "new york": "America/New_York",
    "nyc": "America/New_York",
    "boston": "America/New_York",
    "miami": "America/New_York",
    "toronto": "America/Toronto",
    "chicago": "America/Chicago",
    "denver": "America/Denver",
    "los angeles": "America/Los_Angeles",
    "la": "America/Los_Angeles",
    "san francisco": "America/Los_Angeles",
    "seattle": "America/Los_Angeles",
    "vancouver": "America/Vancouver",
    "sao paulo": "America/Sao_Paulo",
    "cairo": "Africa/Cairo",
    "moscow": "Europe/Moscow",
    "utc": "UTC",
    "gmt": "UTC",
}


def _resolve_zone(place: str) -> tuple[str | None, str]:
    raw = (place or "").strip()
    if not raw:
        return None, ""
    low = raw.casefold()
    if low in _ALIASES:
        return _ALIASES[low], raw
    # Direct IANA name (e.g. America/New_York).
    try:
        ZoneInfo(raw)
        return raw, raw
    except Exception:
        pass
    # Geocode via core.weather_met if available + tzfpy offline lookup.
    try:
        from core import weather_met
        geo = weather_met.place_of(raw)
        if geo:
            lat, lon = geo.get("lat"), geo.get("lon")
            tz_name = geo.get("tz") or ""
            if not tz_name and lat is not None and lon is not None:
                try:
                    import tzfpy
                    tz_name = tzfpy.get_tz(float(lon), float(lat)) or ""
                except Exception:
                    tz_name = ""
            if tz_name:
                return tz_name, str(geo.get("name") or raw)
    except Exception:
        pass
    return None, raw


def _fmt_offset(dt: datetime) -> str:
    off = dt.utcoffset()
    if off is None:
        return "UTC"
    total_m = int(off.total_seconds() // 60)
    sign = "+" if total_m >= 0 else "-"
    total_m = abs(total_m)
    return f"UTC{sign}{total_m // 60:02d}:{total_m % 60:02d}"


def _difference(there: datetime, here: datetime) -> str:
    off_t = there.utcoffset()
    off_h = here.utcoffset()
    if off_t is None or off_h is None:
        return ""
    diff_min = int(round((off_t.total_seconds() - off_h.total_seconds()) / 60))
    if diff_min == 0:
        return "the same time as your local time"
    direction = "ahead of" if diff_min > 0 else "behind"
    diff_min = abs(diff_min)
    h, m = divmod(diff_min, 60)
    span = f"{h} h {m} min" if h and m else (f"{h} h" if h else f"{m} min")
    return f"{span} {direction} your local time"


def world_time(parameters: dict, player=None, **_kw) -> str:
    place = str((parameters or {}).get("place") or "").strip()
    if not place:
        here = datetime.now().astimezone()
        return f"Local time is {here.strftime('%H:%M')} on {here.strftime('%A, %d %B %Y')} ({_fmt_offset(here)})."
    tz_name, label = _resolve_zone(place)
    if not tz_name:
        return f"Could not determine the timezone for '{place}'."
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        return f"Timezone '{tz_name}' is unavailable on this system."
    now_utc = datetime.now(timezone.utc)
    there = now_utc.astimezone(tz)
    here = now_utc.astimezone()
    diff = _difference(there, here)
    return (
        f"In {label} ({tz_name}), it is {there.strftime('%H:%M')} on "
        f"{there.strftime('%A, %d %B %Y')} ({_fmt_offset(there)})"
        + (f" — {diff}." if diff else ".")
    )


TOOL = {
    "name": "world_time",
    "description": (
        "Exact current local time, date, UTC offset, and time difference for any city, country, "
        "or IANA timezone (DST-aware)."
    ),
    "brief": "Exact local time in any city or country.",
    "tier": "core",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "place": {"type": "STRING", "description": "City, country, or IANA timezone name."},
        },
    },
    "handler": world_time,
}
