"""Your own per-event actions and notes (tracking.json).

    python tracking.py        # validate tracking.json and print a summary

Used by build_view.py (notes under each event in SCREENING.md) and actions.py
(an "Open actions" section in ACTIONS.md, which is also emailed).
"""
import datetime
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent  # tracking/
TRACKING_JSON = HERE / "tracking.json"
EVENTS_DIR = HERE.parent / "event_screening" / "events"

STATUS_LABELS = {
    "interested": "Interested",
    "info_requested": "Info requested",
    "in_discussion": "In discussion",
    "registered": "Registered",
    "confirmed": "Confirmed",
    "declined": "Declined",
}
WAITING_STATUSES = {"info_requested", "in_discussion"}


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
    return errors, warnings


def _short_date(iso: str) -> str:
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def readme_block(entry: dict) -> str:
    """Markdown shown under an event in SCREENING.md."""
    lines = [f"> **Your tracking: {STATUS_LABELS.get(entry.get('status'), entry.get('status'))}**"]
    if entry.get("event_research"):
        lines.append(f"> - [Research report]({entry['event_research']})")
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


def open_actions_markdown(data: dict, events_by_id: dict[str, dict]) -> str:
    """The 'Open actions' section for ACTIONS.md: events waiting on a reply plus unfinished todos.
    Returns an empty string when there is nothing open."""
    rows: list[tuple[str, str]] = []  # (sort key, markdown line)
    for eid, entry in data.get("events", {}).items():
        ev = events_by_id.get(eid)
        if ev is None:
            continue
        meta = ev.get("metadata", {})
        place = ", ".join(x for x in [meta.get("city")] if x)
        when = meta.get("start") and _short_date(meta["start"]) or "TBD"
        label = f"**{meta.get('name') or eid}** ({when}{' · ' + place if place else ''})"

        if entry.get("status") in WAITING_STATUSES:
            last = max(entry.get("log", []), key=lambda x: x["date"], default=None)
            detail = f"{last['note']} ({_short_date(last['date'])})" if last else STATUS_LABELS[entry["status"]]
            rows.append(("9999-99-99", f"- {label}: waiting. {STATUS_LABELS[entry['status']]}: {detail}"))
        for item in entry.get("todo", []):
            if item.get("done"):
                continue
            link = f" ([link]({item['link']}))" if item.get("link") else ""
            due = f" (due {_short_date(item['due'])})" if item.get("due") else ""
            rows.append((item.get("due") or "9999-99-99", f"- {label}: {item['task']}{due}{link}"))
    if not rows:
        return ""
    rows.sort(key=lambda r: r[0])
    return "## Open actions\n" + "\n".join(r[1] for r in rows) + "\n"


def tracked_page(data: dict, events_by_id: dict[str, dict]) -> str:
    """Contents of TRACKING.md: every tracked event, soonest first."""
    rows = []
    for eid, entry in data.get("events", {}).items():
        ev = events_by_id.get(eid)
        if ev is not None:
            rows.append((ev["metadata"].get("start") or "9999-99-99", eid, entry, ev))
    rows.sort(key=lambda r: (r[0], r[1]))
    n = len(rows)
    out = [
        "# Tracked events\n",
        f"*{n} tracked {'event' if n == 1 else 'events'}* · [Screening](SCREENING.md)\n",
        "---\n",
    ]
    if not rows:
        out.append("_No events are tracked yet. Add them in tracking.json._\n")
    for _, eid, entry, ev in rows:
        m = ev["metadata"]
        loc = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
        out.append(f"## {m.get('name') or eid}\n")
        out.append(f"**{STATUS_LABELS.get(entry.get('status'), entry.get('status'))}** · "
                   f"{m.get('start') or 'TBD'} · {loc} · [Event website]({m.get('url') or '#'})\n")
        if entry.get("event_research"):
            out.append(f"- [Research report]({entry['event_research']})")
        for item in sorted(entry.get("log", []), key=lambda x: x["date"]):
            link = f" ([link]({item['link']}))" if item.get("link") else ""
            out.append(f"- {item['date']}: {item['note']}{link}")
        for item in entry.get("todo", []):
            box = "☑" if item.get("done") else "☐"
            link = f" ([link]({item['link']}))" if item.get("link") else ""
            due = f" (due {item['due']})" if item.get("due") else ""
            out.append(f"- {box} {item['task']}{due}{link}")
        out.append("\n---\n")
    return "\n".join(out) + "\n"


def main() -> int:
    data = load()
    ids = {p.stem for p in EVENTS_DIR.glob("*.json")}
    errors, warnings = validate(data, ids)
    for w in warnings:
        print(f"warning: {w}")
    if errors:
        print(f"{TRACKING_JSON} has {len(errors)} problem(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    events = data.get("events", {})
    open_todos = sum(1 for e in events.values() for t in e.get("todo", []) if not t.get("done"))
    print(f"{TRACKING_JSON}: {len(events)} tracked event(s), {open_todos} open todo(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
