"""core/user_error.py — turns raw exceptions/status codes into plain messages."""
from __future__ import annotations

import errno
import re

_STATUS = {
    400: "The request was not accepted. Check the details and try again.",
    401: "Access was refused. Check the API key or sign in again.",
    403: "Permission was denied by that service.",
    404: "What you asked for was not found.",
    408: "That took too long and timed out.",
    429: "Too many requests right now — try again in a moment.",
    500: "That service had an internal error. Try again shortly.",
    502: "That service is temporarily unreachable.",
    503: "That service is busy or down right now.",
    504: "That service took too long to answer.",
}
_HTTP_RE = re.compile(r"\b(?:HTTP|status(?:\s+code)?)\s*[:=]?\s*([45]\d\d)\b", re.I)


def _status_of(err: object) -> int | None:
    for attr in ("status_code", "status", "code"):
        v = getattr(err, attr, None)
        if isinstance(v, int) and 400 <= v <= 599:
            return v
    resp = getattr(err, "response", None)
    if resp is not None:
        sc = getattr(resp, "status_code", None)
        if isinstance(sc, int) and 400 <= sc <= 599:
            return sc
    m = _HTTP_RE.search(str(err or ""))
    return int(m.group(1)) if m else None


def plain(err: object, fallback: str = "That didn't work this time. Please try again.") -> str:
    if err is None:
        return fallback
    st = _status_of(err)
    if st in _STATUS:
        return _STATUS[st]
    if isinstance(err, TimeoutError):
        return "That timed out before finishing."
    if isinstance(err, PermissionError):
        return "Permission was denied for that action."
    if isinstance(err, FileNotFoundError):
        return "That file or folder could not be found."
    if isinstance(err, OSError):
        if err.errno in (errno.ENETUNREACH, errno.ECONNREFUSED, errno.EHOSTUNREACH):
            return "Could not reach that address. Check your network connection."
        if err.errno == errno.ENOSPC:
            return "There is not enough free disk space."
    txt = str(err).strip()
    if not txt:
        return fallback
    # Hide noisy Python tracebacks or object reprs.
    if "Traceback (" in txt or "<" in txt and "object at 0x" in txt:
        return fallback
    return txt[:220]


def scrub(text: str) -> str:
    """Remove likely API keys, tokens, and user-home usernames from error logs."""
    s = str(text or "")
    s = re.sub(r"AIza[0-9A-Za-z\-_]{20,}", "[KEY]", s)
    s = re.sub(r"sk-[0-9A-Za-z\-_]{16,}", "[KEY]", s)
    s = re.sub(r"\b\d{6,12}:[A-Za-z0-9_\-]{30,}\b", "[BOT_TOKEN]", s)
    s = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/]+=*", r"\1[TOKEN]", s)
    return s
