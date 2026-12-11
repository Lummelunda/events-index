"""Your own per-event actions and notes (tracking.json).

    python event_screening/tracking.py        # validate tracking.json and print a summary

Used by build_view.py (notes under each event in SCREENING.md) and actions.py (the 'Tracked events' table in ACTIONS.md)
"""
import datetime
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
TRACKING_JSON = HERE / "tracking.json"
EVENTS_DIR = HERE / "events"

STATUS_LABELS = {
    "interested": "Interested",
    "info_requested": "Info requested",
    "in_discussion": "In discussion",
    "registered": "Registered",
    "confirmed": "Confirmed",
    "declined": "Declined",
}
WAITING_STATUSES = {"info_requested", "in_discussion"}
CHASE_AFTER_DAYS = 7  # a waiting item with no reply this many days after it was asked is flagged


def load(path: Path = TRACKING_JSON) -> dict:
    """Load tracking data; a missing file means nothing is tracked."""
    if not path.exists():
        return {"events": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def _is_date(value: object) -> bool:
    try:
        datetime.date.fromisoformat(str(value))
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)))
    except ValueError:
        return False


def _is_url(value: object) -> bool:
    p = urlparse(str(value))
    return p.scheme in ("http", "https") and bool(p.netloc)


def validate(data: dict, event_ids: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). An unknown event id is only a warning: when an event moves to a
    new edition its file name changes, and that must not break the README build."""
    errors: list[str] = []
    warnings: list[str] = []
    events = data.get("events")
    if not isinstance(events, dict):
        return ["'events' must be an object keyed by event id"], warnings

    for eid, entry in events.items():
        if event_ids is not None and eid not in event_ids:
            warnings.append(f"{eid}: no matching file in events/ (renamed or past event?)")
        if entry.get("status") not in STATUS_LABELS:
            errors.append(f"{eid}: unknown status {entry.get('status')!r} (use one of {sorted(STATUS_LABELS)})")
        if entry.get("event_research") and not _is_url(entry["event_research"]):
            errors.append(f"{eid}: event_research must be a URL (the one-page report)")
        notes = entry.get("research_notes")
        if notes and not (str(notes).startswith("event_research/") and (ROOT / notes).is_file()):
            errors.append(f"{eid}: research_notes must be the path of an existing notes file under event_research/")
        for i, item in enumerate(entry.get("log", [])):
            if not _is_date(item.get("date")):
                errors.append(f"{eid}: log[{i}] needs a date as YYYY-MM-DD")
            if not str(item.get("note", "")).strip():
                errors.append(f"{eid}: log[{i}] needs a note")
            if item.get("link") and not _is_url(item["link"]):
                errors.append(f"{eid}: log[{i}] link is not a valid URL")
        for i, item in enumerate(entry.get("todo", [])):
            if not str(item.get("task", "")).strip():
                errors.append(f"{eid}: todo[{i}] needs a task")
            if not isinstance(item.get("done"), bool):
                errors.append(f"{eid}: todo[{i}] needs done: true or false")
            if item.get("due") is not None and not _is_date(item["due"]):
                errors.append(f"{eid}: todo[{i}] due must be null or YYYY-MM-DD")
            if item.get("link") and not _is_url(item["link"]):
                errors.append(f"{eid}: todo[{i}] link is not a valid URL")
        for i, item in enumerate(entry.get("waiting", [])):
            if not str(item.get("what", "")).strip():
                errors.append(f"{eid}: waiting[{i}] needs 'what' (what you are waiting for)")
            if not _is_date(item.get("asked")):
                errors.append(f"{eid}: waiting[{i}] needs asked as YYYY-MM-DD")
            if not isinstance(item.get("done"), bool):
                errors.append(f"{eid}: waiting[{i}] needs done: true or false (true once the answer is logged)")
            if item.get("link") and not _is_url(item["link"]):
                errors.append(f"{eid}: waiting[{i}] link is not a valid URL")
    # The habit: research notes must be linked from the event listing.
    linked = {e.get("research_notes") for e in events.values()}
    for notes in sorted((ROOT / "event_research").glob("*/notes.md")):
        rel = notes.relative_to(ROOT).as_posix()
        if rel not in linked:
            warnings.append(f"{rel} is not linked from any event: add research_notes to the event's entry in tracking.json")
    return errors, warnings


def research_links(entry: dict) -> list[tuple[str, str]]:
    """Link to this event's research: the one-page report (a Google Doc) if there is one, otherwise the working notes in the repo."""
    if entry.get("event_research"):
        return [("Research report", entry["event_research"])]  # the report links to its notes, so show only the report
    if entry.get("research_notes"):
        return [("Research notes", entry["research_notes"])]
    return []


def _short_date(iso: str) -> str:
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def readme_block(entry: dict) -> str:
    """Markdown shown under an event in SCREENING.md."""
    lines = [f"> **Your tracking: {STATUS_LABELS.get(entry.get('status'), entry.get('status'))}**"]
    for label, url in research_links(entry):
        lines.append(f"> - [{label}]({url})")
    for item in sorted(entry.get("log", []), key=lambda x: x["date"]):
        link = f" ([link]({item['link']}))" if item.get("link") else ""
        lines.append(f"> - {item['date']}: {item['note']}{link}")
    for item in entry.get("todo", []):
        if item.get("done"):
            continue
        link = f" ([link]({item['link']}))" if item.get("link") else ""
        due = f" (due {item['due']})" if item.get("due") else ""
        lines.append(f"> - ☐ {item['task']}{due}{link}")
    return "\n".join(lines) + "\n"


def _cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "/")


def tracked_events_markdown(data: dict, events_by_id: dict[str, dict], anchors: dict[str, str] | None = None,
                        today: datetime.date | None = None) -> str:
    """The 'Tracked events' table for ACTIONS.md: one row per tracked event with status, next step
    (open to-dos and things we are waiting for) and the latest note. Rows are ordered by event date.
    Overdue to-dos, and waiting items with no reply after a week, carry a visible tag."""
    anchors = anchors or {}
    today = today or datetime.date.today()
    rows: list[tuple[str, str]] = []  # (event start, markdown row)
    for eid, entry in data.get("events", {}).items():
        ev = events_by_id.get(eid)
        if ev is None:
            continue
        meta = ev.get("metadata", {})
        name = _cell(meta.get("name") or eid)
        slug = anchors.get(meta.get("name") or "Untitled")
        name_md = f"[{name}](SCREENING.md#{slug})" if slug else name
        start = meta.get("start")
        when = f"{_short_date(start)} · {meta['city']}" if start and meta.get("city") else (
            _short_date(start) if start else "TBD")

        steps = []
        for item in entry.get("todo", []):
            if item.get("done"):
                continue
            link = f" ([link]({item['link']}))" if item.get("link") else ""
            due = item.get("due")
            tag, due_txt = "", ""
            if due:
                due_txt = f" (due {_short_date(due)})"
                d = datetime.date.fromisoformat(due)
                if d < today:
                    tag = "**⚠️ Overdue** "
                elif d == today:
                    tag = "**⏰ Due today** "
            steps.append(f"{tag}{_cell(item['task'])}{due_txt}{link}")
        for item in entry.get("waiting", []):
            if item.get("done"):
                continue
            asked = datetime.date.fromisoformat(item["asked"])
            who = f" from {_cell(item['from'])}" if item.get("from") else ""
            link = f" ([link]({item['link']}))" if item.get("link") else ""
            overdue = today >= asked + datetime.timedelta(days=CHASE_AFTER_DAYS)
            tag = "**⚠️** " if overdue else ""
            tail = f" (asked {_short_date(item['asked'])}, no reply after a week)" if overdue else f" (asked {_short_date(item['asked'])})"
            steps.append(f"{tag}Waiting for {_cell(item['what'])}{who}{tail}{link}")
        if not steps and entry.get("status") in WAITING_STATUSES:
            steps.append("Waiting for a reply")
        if not steps and entry.get("status") == "declined":
            steps.append("None (decided not to go)")
        next_step = "<br>".join(steps) if steps else "–"

        last = max(reversed(entry.get("log", [])), key=lambda x: x["date"], default=None)  # on a date tie the later entry wins
        note = f"{_short_date(last['date'])}: {_cell(last['note'])}" if last else ""
        for label, url in research_links(entry):
            note = (note + " · " if note else "") + f"[{label}]({url})"
        note = note or "–"

        rows.append((start or "9999-99-99",
                     f"| {name_md} | {when} | {STATUS_LABELS.get(entry.get('status'), entry.get('status'))} "
                     f"| {next_step} | {note} |"))
    if not rows:
        return ""
    rows.sort(key=lambda r: r[0])
    head = ("## Tracked events\n\nThe events we follow, kept in [`event_screening/tracking.json`]"
            "(event_screening/tracking.json). Add or update them there.\n\n"
            "| Event | Date & City | Status | Next step | Latest note |\n"
            "| :--- | :--- | :--- | :--- | :--- |\n")
    return head + "\n".join(r[1] for r in rows) + "\n"


def status_label(entry: dict) -> str:
    return STATUS_LABELS.get(entry.get("status"), entry.get("status") or "")


def main() -> int:
    data = load()
    ids = {p.stem for p in EVENTS_DIR.glob("*.json")}
    errors, warnings = validate(data, ids)
    for w in warnings:
        print(f"::warning::{w}" if os.environ.get("GITHUB_ACTIONS") else f"warning: {w}")
    if errors:
        print(f"{TRACKING_JSON} has {len(errors)} problem(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    events = data.get("events", {})
    open_todos = sum(1 for e in events.values() for t in e.get("todo", []) if not t.get("done"))
    waiting = sum(1 for e in events.values() for t in e.get("waiting", []) if not t.get("done"))
    print(f"{TRACKING_JSON}: {len(events)} tracked event(s), {open_todos} open todo(s), {waiting} waiting item(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
