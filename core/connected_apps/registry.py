"""core/connected_apps/registry.py — Live MCP Registry search, curated official catalog,
trust/publisher classification, connection options (Internet / local runtime), and JSON import.
"""
from __future__ import annotations

import json
import shutil
import urllib.parse
import urllib.request

_REGISTRY_BASE = "https://registry.modelcontextprotocol.io"
_REGISTRY_PATHS = ("/v0.1/servers", "/v0/servers")
_RUNTIME_BY_TYPE = {"npm": "npx", "pypi": "uvx", "oci": "docker"}
_USER_AGENT = "jarvis-connected-apps/1"

_CATALOG: list[dict] = [
    {
        "title": "Canva",
        "kind": "remote",
        "source": "https://mcp.canva.com/mcp",
        "publisher": "canva.com",
        "trust": "official",
        "website": "https://www.canva.com",
        "summary": "Create, search, resize, edit, and export Canva designs.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.canva.com/mcp"}],
    },
    {
        "title": "Figma",
        "kind": "remote",
        "source": "https://mcp.figma.com/mcp",
        "publisher": "figma.com",
        "trust": "official",
        "website": "https://www.figma.com",
        "summary": "Inspect Figma files, frames, design tokens, and components.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.figma.com/mcp"}],
    },
    {
        "title": "GitHub",
        "kind": "remote",
        "source": "https://api.githubcopilot.com/mcp/",
        "publisher": "GitHub",
        "trust": "official",
        "website": "https://github.com",
        "summary": "Issues, pull requests, repositories, and code search.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://api.githubcopilot.com/mcp/"}],
    },
    {
        "title": "Notion",
        "kind": "remote",
        "source": "https://mcp.notion.com/mcp",
        "publisher": "notion.so",
        "trust": "official",
        "website": "https://www.notion.so",
        "summary": "Search, read, and update Notion pages and databases.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.notion.com/mcp"}],
    },
    {
        "title": "Linear",
        "kind": "remote",
        "source": "https://mcp.linear.app/mcp",
        "publisher": "linear.app",
        "trust": "official",
        "website": "https://linear.app",
        "summary": "Manage Linear issues, projects, teams, and cycles.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.linear.app/mcp"}],
    },
    {
        "title": "Stripe",
        "kind": "remote",
        "source": "https://mcp.stripe.com",
        "publisher": "stripe.com",
        "trust": "official",
        "website": "https://stripe.com",
        "summary": "Customers, invoices, payment links, and balances.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.stripe.com"}],
    },
    {
        "title": "Supabase",
        "kind": "remote",
        "source": "https://mcp.supabase.com/mcp",
        "publisher": "supabase.com",
        "trust": "official",
        "website": "https://supabase.com",
        "summary": "Query tables, manage schemas, migrations, and projects.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.supabase.com/mcp"}],
    },
    {
        "title": "Sentry",
        "kind": "remote",
        "source": "https://mcp.sentry.dev/mcp",
        "publisher": "sentry.io",
        "trust": "official",
        "website": "https://sentry.io",
        "summary": "Search errors, stack traces, issues, and releases.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.sentry.dev/mcp"}],
    },
    {
        "title": "Atlassian (Jira & Confluence)",
        "kind": "remote",
        "source": "https://mcp.atlassian.com/v1/sse",
        "publisher": "atlassian.com",
        "trust": "official",
        "website": "https://www.atlassian.com",
        "summary": "Jira issues, boards, sprints, and Confluence pages.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.atlassian.com/v1/sse"}],
    },
    {
        "title": "Asana",
        "kind": "remote",
        "source": "https://mcp.asana.com/sse",
        "publisher": "asana.com",
        "trust": "official",
        "website": "https://asana.com",
        "summary": "Tasks, projects, portfolios, and team assignments.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.asana.com/sse"}],
    },
    {
        "title": "PayPal",
        "kind": "remote",
        "source": "https://mcp.paypal.com/mcp",
        "publisher": "paypal.com",
        "trust": "official",
        "website": "https://www.paypal.com",
        "summary": "Invoices, orders, transactions, and refunds.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.paypal.com/mcp"}],
    },
    {
        "title": "Intercom",
        "kind": "remote",
        "source": "https://mcp.intercom.com/mcp",
        "publisher": "intercom.com",
        "trust": "official",
        "website": "https://www.intercom.com",
        "summary": "Search support conversations, tickets, and contacts.",
        "options": [{"label": "Internet", "kind": "remote", "source": "https://mcp.intercom.com/mcp"}],
    },
    {
        "title": "Filesystem (Local)",
        "kind": "local",
        "runtime": "npx",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem"],
        "source": "npx -y @modelcontextprotocol/server-filesystem",
        "publisher": "modelcontextprotocol.io",
        "trust": "official",
        "summary": "Read and edit files inside a permitted local folder.",
        "options": [{
            "label": "This computer (npx)",
            "kind": "local",
            "runtime": "npx",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem"],
            "source": "npx -y @modelcontextprotocol/server-filesystem",
        }],
    },
]


def runtime_available(runtime: str) -> bool:
    return bool(shutil.which(str(runtime or "")))


def _pretty_title(name: str, explicit_title: str = "") -> str:
    if explicit_title and explicit_title.strip():
        return explicit_title.strip()
    short = str(name or "").split("/")[-1]
    short = short.replace("-mcp", "").replace("mcp-", "").replace("_", " ").replace("-", " ")
    return short.strip().title() or name


def _classify_publisher(raw_name: str, website: str = "") -> tuple[str, str]:
    """Return (publisher_label, trust_kind: 'official'|'domain'|'other')."""
    ns, _, _ = str(raw_name or "").partition("/")
    if ns.startswith("io.github."):
        return ns.replace("io.github.", "", 1), "other"
    parts = [p for p in ns.split(".") if p]
    if len(parts) >= 2:
        domain = ".".join(reversed(parts[-2:]))
        if website and domain.lower() in website.lower():
            return domain, "official"
        return domain, "domain"
    if website:
        host = urllib.parse.urlsplit(website).hostname or ""
        if host:
            return host.replace("www.", ""), "domain"
    return ns or "community", "other"


def _parse_registry_entry(item: dict) -> dict | None:
    sv = item.get("server") if isinstance(item.get("server"), dict) else item
    if not isinstance(sv, dict):
        return None
    raw_name = str(sv.get("name") or "").strip()
    if not raw_name:
        return None
    title = _pretty_title(raw_name, str(sv.get("title") or ""))
    summary = str(sv.get("description") or "").strip()
    website = str(sv.get("websiteUrl") or "").strip()
    publisher, trust = _classify_publisher(raw_name, website)

    options: list[dict] = []
    for rem in (sv.get("remotes") or []):
        if not isinstance(rem, dict):
            continue
        url = str(rem.get("url") or "").strip()
        if not url.startswith("https://"):
            continue
        headers = {}
        for h in (rem.get("headers") or []):
            if isinstance(h, dict) and h.get("name"):
                headers[str(h["name"])] = str(h.get("default") or h.get("value") or "")
        options.append({
            "label": "Internet",
            "kind": "remote",
            "source": url,
            "headers": headers,
        })

    for pkg in (sv.get("packages") or []):
        if not isinstance(pkg, dict):
            continue
        rtype = str(pkg.get("registryType") or pkg.get("registry_type") or "").lower()
        rt = _RUNTIME_BY_TYPE.get(rtype)
        ident = str(pkg.get("identifier") or pkg.get("name") or "").strip()
        if not rt or not ident:
            continue
        if rt == "npx":
            args = ["-y", ident]
        elif rt == "uvx":
            args = [ident]
        else:
            args = ["run", "-i", "--rm", ident]
        options.append({
            "label": f"This computer ({rt})",
            "kind": "local",
            "runtime": rt,
            "command": rt,
            "args": args,
            "source": f"{rt} {' '.join(args)}",
            "available": runtime_available(rt),
        })

    if not options:
        return None

    first = options[0]
    out = {
        "name": raw_name,
        "title": title,
        "kind": first["kind"],
        "source": first["source"],
        "command": first.get("command", ""),
        "args": list(first.get("args") or []),
        "runtime": first.get("runtime", ""),
        "headers": dict(first.get("headers") or {}),
        "publisher": publisher,
        "trust": trust,
        "website": website,
        "summary": summary or f"Connect {title} via Model Context Protocol.",
        "options": options,
    }
    return out


def search_curated(query: str) -> list[dict]:
    q = (query or "").strip().casefold()
    if not q:
        return [dict(c) for c in _CATALOG]
    if q.startswith("https://"):
        host = urllib.parse.urlsplit(q).hostname or "custom"
        url = query.strip()
        return [{
            "title": host.replace("mcp.", "").split(".")[0].capitalize(),
            "kind": "remote",
            "source": url,
            "publisher": host,
            "trust": "domain",
            "summary": f"Connect directly to {url}",
            "options": [{"label": "Internet", "kind": "remote", "source": url}],
        }]
    return [
        dict(c) for c in _CATALOG
        if q in c["title"].casefold()
        or q in c["summary"].casefold()
        or q in c.get("publisher", "").casefold()
    ]


def search_live(query: str, limit: int = 16, timeout: float = 8.0) -> tuple[list[dict], str]:
    """Search curated official apps + live registry.modelcontextprotocol.io.

    Returns (results, error_message). If the registry is unreachable, curated
    hits are still returned along with a friendly error string.
    """
    q_raw = (query or "").strip()
    if not q_raw:
        return search_curated(""), ""
    if q_raw.startswith("https://"):
        return search_curated(q_raw), ""

    curated = search_curated(q_raw)
    seen_sources = {c["source"].rstrip("/").casefold() for c in curated}
    seen_titles = {c["title"].casefold() for c in curated}

    remote_hits: list[dict] = []
    err = ""
    params = urllib.parse.urlencode({"search": q_raw, "limit": max(5, min(30, int(limit)))})
    fetched = False
    for path in _REGISTRY_PATHS:
        url = f"{_REGISTRY_BASE}{path}?{params}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                doc = json.loads(resp.read().decode("utf-8", errors="replace"))
            servers = doc.get("servers") if isinstance(doc, dict) else (doc if isinstance(doc, list) else [])
            for item in (servers or []):
                parsed = _parse_registry_entry(item)
                if not parsed:
                    continue
                src_k = parsed["source"].rstrip("/").casefold()
                if src_k in seen_sources:
                    continue
                # Skip duplicate title only when same trust tier.
                if parsed["title"].casefold() in seen_titles and parsed["trust"] != "official":
                    continue
                seen_sources.add(src_k)
                remote_hits.append(parsed)
            fetched = True
            break
        except Exception as e:
            err = f"Registry unreachable: {e}"

    # Sort remote hits: official -> domain -> community, remote over local.
    trust_rank = {"official": 0, "domain": 1, "other": 2}
    remote_hits.sort(key=lambda r: (trust_rank.get(r.get("trust", "other"), 3), 0 if r["kind"] == "remote" else 1, r["title"].casefold()))

    combined = curated + remote_hits
    if fetched:
        err = ""
    return combined[:limit], err


def search(query: str) -> list[dict]:
    """Backwards-compatible instant catalog search (never blocks on network)."""
    return search_curated(query)


def parse_mcp_servers_json(raw: str) -> list[dict]:
    """Parse standard `{\"mcpServers\": {name: {url|command, args, env}}}` JSON."""
    doc = json.loads(raw)
    if not isinstance(doc, dict):
        raise ValueError("JSON root must be an object")
    servers = doc.get("mcpServers") if "mcpServers" in doc else doc
    if not isinstance(servers, dict) or not servers:
        raise ValueError("No mcpServers entries found")
    out: list[dict] = []
    for name, cfg in servers.items():
        if not isinstance(cfg, dict):
            continue
        url = str(cfg.get("url") or "").strip()
        cmd = str(cfg.get("command") or "").strip()
        if url:
            if not url.startswith("https://"):
                raise ValueError(f"Server '{name}' URL must start with https://")
            out.append({
                "title": str(name),
                "kind": "remote",
                "source": url,
                "headers": dict(cfg.get("headers") or {}),
                "publisher": urllib.parse.urlsplit(url).hostname or "custom",
                "trust": "domain",
            })
        elif cmd:
            args = [str(a) for a in (cfg.get("args") or [])]
            out.append({
                "title": str(name),
                "kind": "local",
                "runtime": cmd,
                "command": cmd,
                "args": args,
                "source": f"{cmd} {' '.join(args)}".strip(),
                "publisher": "local",
                "trust": "other",
            })
    if not out:
        raise ValueError("No valid server entries found")
    return out
