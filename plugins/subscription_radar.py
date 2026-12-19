"""plugins/subscription_radar.py — scans Gmail receipts for recurring subscriptions."""
from __future__ import annotations

from core import gemini
from plugins import _google_core

_SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

PLUGIN = {
    "name": "subscription_radar",
    "default_enabled": False,
    "label": "Subscription Radar",
    "summary": "Finds recurring subscriptions and monthly bills from Gmail receipts.",
    "description": "Scan Gmail receipts for recurring paid subscriptions and estimate the monthly total.",
    "setup": ["Requires config/google_credentials.json (same setup as Gmail)."],
    "job": "day",
    "guarded": True,
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["scan", "remind"]},
            "days": {"type": "INTEGER", "description": "Days before renewal to remind (default 3)."},
        },
    },
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        svc = _google_core.build_service("gmail", "v1", _SCOPES)
        res = svc.users().messages().list(
            userId="me",
            q="(receipt OR invoice OR subscription OR renewal OR billing)",
            maxResults=25,
        ).execute()
        msgs = res.get("messages") or []
        if not msgs:
            return "No subscription receipts found in Gmail."
        snippets = []
        for m in msgs[:20]:
            det = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
                                             metadataHeaders=["From", "Subject", "Date"]).execute()
            hdrs = {h["name"]: h["value"] for h in (det.get("payload") or {}).get("headers") or []}
            snippets.append(f"{hdrs.get('Date', '')} | {hdrs.get('From', '')} | {hdrs.get('Subject', '')} | {det.get('snippet', '')[:120]}")
        prompt = (
            "Identify likely recurring subscriptions from these email headers/snippets and list name, "
            "estimated amount/period, and estimated monthly total:\n" + "\n".join(snippets)
        )
        ans = gemini.text(prompt, tier=gemini.SMART)
        if player is not None and ans:
            player.show_content("SUBSCRIPTION RADAR", ans)
        return ans[:700] or "Could not analyze subscription receipts right now."
    except Exception as e:
        return f"Subscription radar error: {e}"
