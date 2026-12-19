"""core/netquiet.py — quiet retry/backoff helper for non-critical HTTP calls."""
from __future__ import annotations

import time
from typing import Callable, TypeVar

T = TypeVar("T")


def retry(fn: Callable[[], T], attempts: int = 3, delay: float = 0.6,
          default: T | None = None, on_error: Callable[[Exception], None] | None = None):
    last: Exception | None = None
    for i in range(max(1, attempts)):
        try:
            return fn()
        except Exception as e:
            last = e
            if i + 1 < attempts:
                time.sleep(delay * (2 ** i))
    if last is not None and on_error is not None:
        try:
            on_error(last)
        except Exception:
            pass
    return default
