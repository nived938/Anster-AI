"""core/sitesearch.py — direct on-site search URL templates.

Turns "search YouTube for X" or "search GitHub for Y" into the site's own
search URL without guessing query parameter names.
"""
from __future__ import annotations

import re
from urllib.parse import quote_plus, urlparse

_SITES: dict[str, str] = {
    "youtube": "https://www.youtube.com/results?search_query={q}",
    "yt": "https://www.youtube.com/results?search_query={q}",
    "google": "https://www.google.com/search?q={q}",
    "duckduckgo": "https://duckduckgo.com/?q={q}",
    "bing": "https://www.bing.com/search?q={q}",
    "github": "https://github.com/search?q={q}",
    "reddit": "https://www.reddit.com/search/?q={q}",
    "wikipedia": "https://en.wikipedia.org/w/index.php?search={q}",
    "wiki": "https://en.wikipedia.org/w/index.php?search={q}",
    "amazon": "https://www.amazon.com/s?k={q}",
    "ebay": "https://www.ebay.com/sch/i.html?_nkw={q}",
    "spotify": "https://open.spotify.com/search/{q}",
    "netflix": "https://www.netflix.com/search?q={q}",
    "imdb": "https://www.imdb.com/find/?q={q}",
    "stackoverflow": "https://stackoverflow.com/search?q={q}",
    "npm": "https://www.npmjs.com/search?q={q}",
    "pypi": "https://pypi.org/search/?q={q}",
    "maps": "https://www.google.com/maps/search/{q}",
    "google maps": "https://www.google.com/maps/search/{q}",
    "x": "https://x.com/search?q={q}",
    "twitter": "https://x.com/search?q={q}",
    "twitch": "https://www.twitch.tv/search?term={q}",
    "linkedin": "https://www.linkedin.com/search/results/all/?keywords={q}",
    "pinterest": "https://www.pinterest.com/search/pins/?q={q}",
    "etsy": "https://www.etsy.com/search?q={q}",
    "steam": "https://store.steampowered.com/search/?term={q}",
    "arxiv": "https://arxiv.org/search/?query={q}&searchtype=all",
    "hacker news": "https://hn.algolia.com/?q={q}",
}


def _norm(name: str) -> str:
    s = (name or "").strip().casefold()
    if s.startswith(("http://", "https://")):
        host = (urlparse(s).hostname or "").lower()
        s = re.sub(r"^www\.", "", host)
    s = re.sub(r"\.(com|org|net|io|co|tv)$", "", s)
    return re.sub(r"\s+", " ", s).strip()


def search_url(site: str, query: str) -> str | None:
    """Return direct search URL for a known site, or None if unknown."""
    key = _norm(site)
    tpl = _SITES.get(key)
    if not tpl:
        for name, candidate in _SITES.items():
            if key == name or (len(key) >= 3 and name.startswith(key)):
                tpl = candidate
                break
    if not tpl:
        return None
    return tpl.format(q=quote_plus((query or "").strip()))


def supported_sites() -> list[str]:
    return sorted({k for k in _SITES if len(k) > 2})
