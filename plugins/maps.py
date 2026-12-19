"""plugins/maps.py — geocoding, place search, and route links via OpenStreetMap."""
from __future__ import annotations

import urllib.parse
import requests

PLUGIN = {
    "name": "maps",
    "default_enabled": False,
    "label": "Maps & Routes",
    "summary": "Finds locations, coordinates, and opens map routes between places.",
    "description": "Look up a place or calculate a map link/route between origin and destination.",
    "job": "day",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["find", "route"]},
            "place": {"type": "STRING"},
            "destination": {"type": "STRING"},
        },
        "required": ["action"],
    },
}


def _geocode(query: str) -> dict | None:
    r = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": query, "format": "json", "limit": 1},
        headers={"User-Agent": "JARVIS-Mark60/1.0"},
        timeout=10.0,
    )
    r.raise_for_status()
    rows = r.json()
    return rows[0] if rows else None


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        p = parameters or {}
        action = str(p.get("action") or "find").strip().lower()
        place = str(p.get("place") or "").strip()
        dest = str(p.get("destination") or "").strip()
        if action == "route" and dest:
            origin_q = urllib.parse.quote_plus(place) if place else ""
            dest_q = urllib.parse.quote_plus(dest)
            url = f"https://www.google.com/maps/dir/?api=1&destination={dest_q}" + (f"&origin={origin_q}" if origin_q else "")
            if player is not None:
                player.show_content("MAPS — ROUTE", f"From: {place or 'current location'}\nTo: {dest}\n{url}")
            return f"Route link ready for {dest}: {url}"
        if not place:
            return "Tell me which place to look up."
        hit = _geocode(place)
        if not hit:
            return f"Could not find '{place}' on OpenStreetMap."
        out = f"{hit.get('display_name', place)} (lat {hit.get('lat')}, lon {hit.get('lon')})"
        if player is not None:
            player.show_content("MAPS", out)
        return out
    except Exception as e:
        return f"Maps error: {e}"
