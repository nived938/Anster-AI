"""core/connected_apps/runtime.py — async MCP client runtime running on a daemon loop."""
from __future__ import annotations

import asyncio
import concurrent.futures
import threading
from typing import Any


class AppError(RuntimeError):
    def __init__(self, code: str, detail: str = ""):
        self.code = code
        self.detail = detail
        super().__init__(detail or code)


class NeedsSignIn(AppError):
    def __init__(self, detail: str = "Sign in required"):
        super().__init__("signin", detail)


_loop_lock = threading.Lock()
_loop: asyncio.AbstractEventLoop | None = None


def _ensure_loop() -> asyncio.AbstractEventLoop:
    global _loop
    with _loop_lock:
        if _loop is None or _loop.is_closed():
            _loop = asyncio.new_event_loop()
            threading.Thread(target=_loop.run_forever, name="connected-apps", daemon=True).start()
        return _loop


def _run(coro, timeout: float = 25.0) -> Any:
    fut = asyncio.run_coroutine_threadsafe(coro, _ensure_loop())
    try:
        return fut.result(timeout=timeout)
    except concurrent.futures.TimeoutError as e:
        fut.cancel()
        raise AppError("timeout", "The app did not answer in time.") from e


def available() -> bool:
    try:
        import mcp  # noqa: F401
        return True
    except ImportError:
        return False


from contextlib import asynccontextmanager


@asynccontextmanager
async def _open_remote(url: str, headers: dict):
    """Open an MCP Streamable HTTP transport across both mcp 2.x and 1.x APIs."""
    from mcp.client import streamable_http as sh
    if hasattr(sh, "streamable_http_client"):
        create_cli = getattr(sh, "create_mcp_http_client", None)
        if create_cli is not None:
            async with create_cli(headers=headers or None) as http_cli:
                async with sh.streamable_http_client(url, http_client=http_cli) as streams:
                    yield streams[0], streams[1]
        else:
            import httpx
            async with httpx.AsyncClient(headers=headers or None, timeout=30.0) as http_cli:
                async with sh.streamable_http_client(url, http_client=http_cli) as streams:
                    yield streams[0], streams[1]
    else:
        async with sh.streamablehttp_client(url, headers=headers) as streams:
            yield streams[0], streams[1]


def list_tools(entry: dict, bearer_token: str = "") -> list[dict]:
    if not available():
        raise AppError("runtime-missing", "Install the 'mcp' package to connect MCP apps.")
    kind = entry.get("kind", "remote")
    if kind == "remote":
        url = str(entry.get("source") or "")
        if not url.startswith("https://"):
            raise AppError("unreachable", "Remote MCP URL must start with https://")

        async def _probe():
            from mcp import ClientSession
            headers = dict(entry.get("headers") or {})
            if bearer_token:
                headers["Authorization"] = f"Bearer {bearer_token}"
            async with _open_remote(url, headers) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    res = await session.list_tools()
                    return [
                        {"name": t.name, "description": t.description or "", "inputSchema": getattr(t, "inputSchema", {})}
                        for t in (res.tools or [])
                    ]

        try:
            return _run(_probe(), timeout=20.0)
        except AppError:
            raise
        except Exception as e:
            leaves = []
            stack = [e]
            while stack:
                cur = stack.pop()
                subs = getattr(cur, "exceptions", None)
                if subs:
                    stack.extend(subs)
                else:
                    leaves.append(cur)
            msg = " | ".join(str(x) for x in leaves if str(x)) or str(e)
            low = msg.lower()
            if "401" in low or "403" in low or "unauthorized" in low or "invalid_token" in low or "no access token" in low:
                raise NeedsSignIn(msg) from e
            # mcp 2.x masks HTTP 401 as MCPError(-32603, "Server returned an error response").
            if not bearer_token and ("server returned an error" in low or "error response" in low):
                from core.connected_apps import oauth as _oa
                if _oa.probe_auth(entry).get("mode") in ("oauth", "key"):
                    raise NeedsSignIn("Sign-in or API key required.") from e
            raise AppError("unreachable", msg) from e

    # Local stdio MCP server.
    cmd = str(entry.get("command") or "")
    args = list(entry.get("args") or [])

    async def _probe_local():
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        params = StdioServerParameters(command=cmd, args=args)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                res = await session.list_tools()
                return [
                    {"name": t.name, "description": t.description or "", "inputSchema": getattr(t, "inputSchema", {})}
                    for t in (res.tools or [])
                ]

    try:
        return _run(_probe_local(), timeout=25.0)
    except Exception as e:
        raise AppError("start-failed", str(e)) from e


def call_tool(entry: dict, tool_name: str, arguments: dict, bearer_token: str = "") -> str:
    if not available():
        raise AppError("runtime-missing", "Install the 'mcp' package to call MCP tools.")
    kind = entry.get("kind", "remote")

    async def _invoke_remote():
        from mcp import ClientSession
        headers = dict(entry.get("headers") or {})
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        async with _open_remote(str(entry["source"]), headers) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                res = await session.call_tool(tool_name, arguments or {})
                return "\n".join(getattr(c, "text", str(c)) for c in (res.content or []))

    async def _invoke_local():
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        params = StdioServerParameters(command=str(entry["command"]), args=list(entry.get("args") or []))
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                res = await session.call_tool(tool_name, arguments or {})
                return "\n".join(getattr(c, "text", str(c)) for c in (res.content or []))

    try:
        return _run(_invoke_remote() if kind == "remote" else _invoke_local(), timeout=30.0)
    except Exception as e:
        raise AppError("server-error", str(e)) from e
