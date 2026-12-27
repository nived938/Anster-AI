"""actions/screen_job.py — Look-before-and-after screen verification & app notes.

Exposes freefall-inspired look -> act -> settle -> look -> verify tools to
JARVIS while respecting Mark 60's existing screen_agent, screenact, and
screenview layers and sharing the single acting_lock.

Can display BEFORE and AFTER step screenshots right inside the JARVIS HUD
multi-image gallery so the user can inspect every verified step.
"""
from __future__ import annotations

from core import outcome, screen_verify


def _log(player, text: str) -> None:
    if player is not None and hasattr(player, "write_log"):
        try:
            player.write_log(text)
        except Exception:
            pass


def screen_job(parameters=None, response=None, player=None, session_memory=None) -> str:
    try:
        params = parameters or {}
        action = str(params.get("action") or "history").strip().lower()

        if action in ("look", "snapshot"):
            show = bool(params.get("show", False))
            snap = screen_verify.snapshot(label="look", save_image=show, include_tree=True)
            if show and snap.image_path and player is not None and hasattr(player, "show_images"):
                try:
                    player.show_images(
                        [{
                            "source": snap.image_path,
                            "local_path": snap.image_path,
                            "title": f"SCREEN · {snap.window_title or 'Active'}",
                            "caption": f"{snap.control_count} named controls",
                            "origin": "DISK",
                        }],
                        title="SCREEN LOOK",
                        selected=0,
                    )
                except Exception:
                    pass
            mons = screen_verify.list_monitors()
            mon_summary = "; ".join(
                f"M{m['index']}:{m['width']}x{m['height']}@({m['left']},{m['top']})"
                f"{'*' if m.get('is_primary') else ''}"
                for m in mons
            )
            return outcome.done(
                "screen_job",
                action="look",
                window=snap.window_title or "unknown",
                controls=snap.control_count,
                size=f"{snap.size[0]}x{snap.size[1]}",
                monitors=max(1, len(mons)),
                layout=mon_summary or "single",
                saved=bool(snap.image_path),
            )

        if action in ("history", "steps", "recent"):
            limit = int(params.get("limit") or 6)
            items = screen_verify.recent_steps(limit=limit)
            if not items:
                return outcome.done("screen_job", action="history", count=0, note="no verified screen steps recorded yet")
            summary = " | ".join(
                f"{it['step_id']}: {it['tool']}.{it['action']} "
                f"{'OK' if it['verified'] else 'NO-CHANGE'} (diff={it['diff_score']})"
                for it in items
            )
            return outcome.done("screen_job", action="history", count=len(items), steps=summary)

        if action in ("show_step", "preview", "compare"):
            rec = screen_verify.find_step(str(params.get("step_id") or ""))
            if not rec:
                return outcome.failed("screen_job", "no matching verified screen step found")
            shown = screen_verify.show_step_images(player, rec)
            return outcome.done(
                "screen_job",
                action="show_step",
                step_id=rec.get("step_id", ""),
                verified=bool(rec.get("verified")),
                diff=rec.get("diff_score", 0.0),
                shown_in_hud=shown,
                reason=rec.get("reason", ""),
            )

        if action == "verify_click":
            x = params.get("x")
            y = params.get("y")
            if x is None or y is None:
                return outcome.failed("screen_job", "x and y coordinates are required for verify_click")
            show = bool(params.get("show", True))
            timeout = float(params.get("timeout") or 2.5)
            try:
                with screen_verify.acting_lock():
                    before = screen_verify.snapshot(label="before", save_image=show)
                    from core import screenact
                    pt = screenact.Point(int(float(x)), int(float(y)), origin="user", label=str(params.get("goal") or "click"))
                    res = screenact.click(pt)
                    if not getattr(res, "ok", False):
                        return outcome.failed("screen_job", f"click failed: {getattr(res, 'error', getattr(res, 'reason', res))}")
                    after, _ = screen_verify.wait_for_change(before, timeout_s=timeout, save_image=show, label="after")
                    rec = screen_verify.compare(
                        before, after, tool="screen_job", action=f"click({int(float(x))},{int(float(y))})",
                        goal=str(params.get("goal") or ""),
                    )
            except screen_verify.AgentActing as exc:
                return outcome.failed("screen_job", str(exc))

            if show:
                screen_verify.show_step_images(player, rec)
            _log(player, f"Screen verify: {'OK' if rec.verified else 'NO CHANGE'} — {rec.reason}")
            if rec.verified:
                return outcome.done(
                    "screen_job",
                    action="verify_click",
                    step_id=rec.step_id,
                    verified=True,
                    diff=rec.diff_score,
                    reason=rec.reason,
                )
            return outcome.unverified(
                "screen_job",
                rec.reason,
                step_id=rec.step_id,
                diff=rec.diff_score,
            )

        if action == "note_add":
            app = str(params.get("app") or "").strip()
            note = str(params.get("note") or "").strip()
            notes = screen_verify.AppNotes().add(app, note)
            return outcome.done("screen_job", action="note_add", app=app, count=len(notes))

        if action == "note_list":
            app = str(params.get("app") or "").strip()
            store = screen_verify.AppNotes()
            if app:
                items = store.get(app)
                return outcome.done("screen_job", action="note_list", app=app, notes="; ".join(items) or "(none)")
            all_notes = store.all()
            return outcome.done(
                "screen_job",
                action="note_list",
                apps=", ".join(sorted(all_notes.keys())) or "(none)",
                count=len(all_notes),
            )

        if action == "note_clear":
            app = str(params.get("app") or "").strip()
            removed = screen_verify.AppNotes().clear(app)
            return outcome.done("screen_job", action="note_clear", app=app, removed=removed)

        if action == "status":
            recent = screen_verify.recent_steps(limit=1)
            last = recent[0] if recent else None
            return outcome.done(
                "screen_job",
                action="status",
                recorded_steps=len(screen_verify.recent_steps(limit=40)),
                last_step=(f"{last['tool']}.{last['action']} verified={last['verified']}" if last else "none"),
            )

        return outcome.failed(
            "screen_job",
            f"unknown action {action!r}",
            valid_actions="look, history, show_step, verify_click, note_add, note_list, note_clear, status",
        )
    except Exception as exc:
        return outcome.failed("screen_job", f"screen_job error: {exc}")


TOOL = {
    "name": "screen_job",
    "brief": (
        "Inspect and verify screen actions before and after doing them (diff "
        "check, step history, BEFORE/AFTER HUD comparison, per-app notes)."
    ),
    "description": (
        "Look-before-and-after verification companion for screen, app and "
        "browser jobs. Captures screen snapshots (action='look'), inspects "
        "recent verified steps from open_app/browser_control/screen_job "
        "(action='history'), shows a step's BEFORE and AFTER screenshots side "
        "by side in the HUD image gallery (action='show_step'), runs a "
        "verified click with settle & diff check (action='verify_click'), and "
        "manages sanitized per-app notes (note_add / note_list / note_clear)."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "look | history | show_step | verify_click | note_add | note_list | note_clear | status",
            },
            "step_id": {
                "type": "STRING",
                "description": "Step ID to display (omit for most recent step).",
            },
            "x": {"type": "NUMBER", "description": "Screen X coordinate for verify_click."},
            "y": {"type": "NUMBER", "description": "Screen Y coordinate for verify_click."},
            "goal": {"type": "STRING", "description": "Short goal label for the step."},
            "show": {"type": "BOOLEAN", "description": "Show BEFORE/AFTER or snapshot in the HUD gallery."},
            "limit": {"type": "INTEGER", "description": "Max history items (default 6)."},
            "timeout": {"type": "NUMBER", "description": "Seconds to wait for screen settle (default 2.5)."},
            "app": {"type": "STRING", "description": "Application name for per-app notes."},
            "note": {"type": "STRING", "description": "Short sanitized instruction note for that app."},
        },
        "required": ["action"],
    },
    "handler": screen_job,
}
