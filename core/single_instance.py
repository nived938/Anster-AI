"""core/single_instance.py — per-user single-instance guard with show signal."""
from __future__ import annotations

import getpass
import hashlib
import os
import socket
import tempfile
import threading
from pathlib import Path
from typing import Callable

from core.paths import data_dir

_sock: socket.socket | None = None


def _key() -> str:
    raw = f"{data_dir()}|{getpass.getuser()}".encode("utf-8", "ignore")
    return hashlib.sha256(raw).hexdigest()[:16]


def _port() -> int:
    # Deterministic loopback port in the ephemeral/private range per install.
    return 49200 + (int(_key()[:4], 16) % 1000)


def acquire(on_show: Callable[[], None] | None = None) -> bool:
    """Return True if this process owns the instance lock, False if another runs."""
    global _sock
    port = _port()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)
        srv.bind(("127.0.0.1", port))
        srv.listen(4)
    except OSError:
        srv.close()
        # Tell the running instance to show itself.
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0) as cli:
                cli.sendall(b"SHOW\n")
        except OSError:
            pass
        return False
    _sock = srv

    def _listen() -> None:
        while _sock is srv:
            try:
                conn, _ = srv.accept()
            except OSError:
                break
            try:
                data = conn.recv(64)
                if b"SHOW" in data and on_show is not None:
                    on_show()
            except Exception:
                pass
            finally:
                try:
                    conn.close()
                except OSError:
                    pass

    threading.Thread(target=_listen, name="single-instance", daemon=True).start()
    return True


def release() -> None:
    global _sock
    s, _sock = _sock, None
    if s is not None:
        try:
            s.close()
        except OSError:
            pass
