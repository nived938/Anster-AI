"""core/tool_args.py — schema-aware argument normalization and coercion."""
from __future__ import annotations

import difflib
import json
import re
from typing import Any


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9_]", "", str(text or "").casefold())


def _coerce(value: Any, spec: dict) -> Any:
    if not isinstance(spec, dict):
        return value
    kind = str(spec.get("type") or "").upper()
    if kind == "BOOLEAN":
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return bool(value)
        s = str(value).strip().casefold()
        if s in ("true", "1", "yes", "on"):
            return True
        if s in ("false", "0", "no", "off"):
            return False
    elif kind == "INTEGER":
        if isinstance(value, bool):
            return int(value)
        try:
            return int(float(str(value).strip()))
        except (TypeError, ValueError):
            return value
    elif kind == "NUMBER":
        try:
            return float(str(value).strip().replace(",", "."))
        except (TypeError, ValueError):
            return value
    elif kind == "STRING":
        if value is None:
            return ""
        out = str(value) if not isinstance(value, (dict, list)) else json.dumps(value, ensure_ascii=False)
        enum = spec.get("enum")
        if isinstance(enum, list) and enum and out not in enum:
            lowered = {str(e).casefold(): e for e in enum}
            if out.casefold() in lowered:
                return lowered[out.casefold()]
            matches = difflib.get_close_matches(out.casefold(), list(lowered.keys()), n=1, cutoff=0.75)
            if matches:
                return lowered[matches[0]]
        return out
    elif kind == "ARRAY":
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            s = value.strip()
            if s.startswith("["):
                try:
                    parsed = json.loads(s)
                    if isinstance(parsed, list):
                        return parsed
                except ValueError:
                    pass
            return [x.strip() for x in s.split(",") if x.strip()]
    return value


def normalize(args: dict | None, schema: dict | None) -> dict:
    """Coerce argument values and match slightly misspelled parameter keys."""
    if not isinstance(args, dict):
        return {}
    props = (schema or {}).get("properties") if isinstance(schema, dict) else None
    if not isinstance(props, dict) or not props:
        return dict(args)
    by_norm = {_norm(k): k for k in props}
    out: dict[str, Any] = {}
    for k, v in args.items():
        target = k if k in props else by_norm.get(_norm(k), k)
        out[target] = _coerce(v, props.get(target, {}))
    return out
