"""plugins/_visual_card.py — normalizes table/chart/checklist/countdown cards."""
from __future__ import annotations


def build_card(title: str, kind: str, subtitle: str = "", rows: list[str] | None = None,
               body: str = "") -> dict:
    parsed_rows = []
    for r in rows or ():
        cells = [c.strip() for c in str(r).split("|")]
        if any(cells):
            parsed_rows.append(cells)
    return {
        "title": str(title or "VISUAL")[:80],
        "kind": str(kind or "table").lower(),
        "subtitle": str(subtitle or "")[:120],
        "rows": parsed_rows,
        "body": str(body or "")[:2000],
    }


def render_text(card: dict) -> str:
    lines = []
    if card.get("subtitle"):
        lines.append(card["subtitle"])
    if card.get("rows"):
        for r in card["rows"]:
            lines.append("  |  ".join(r))
    if card.get("body"):
        lines.append(card["body"])
    return "\n".join(lines).strip()
