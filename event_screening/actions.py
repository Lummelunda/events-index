import json
import os
import re
import sys
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
import tracking
import verdicts

EVENTS_JSON = HERE / "events.json"
PROMPT_FILE = HERE / "actions_prompt.md"
OUTPUT_FILE = ROOT / "ACTIONS.md"

VENICE_BASE_URL = "https://api.venice.ai/api/v1"
DEFAULT_MODEL = "deepseek-v4-1-flash-uncensored"


def strip_outer_fence(text: str) -> str:
    cleaned = text.strip()
    match = re.match(r"^```(?:json|markdown|md)?\s*\n(.*?)\n```$", cleaned, re.DOTALL)
    return match.group(1).strip() if match else cleaned


def parse_items(text: str, valid_ids: set[str]) -> list[dict]:
    """Check the LLM's JSON answer: a list of {id, deadline (YYYY-MM-DD or null), action}."""
    items = json.loads(strip_outer_fence(text))
    if not isinstance(items, list):
        raise ValueError("The LLM answer must be a JSON list.")
    clean = []
    for it in items:
        if it.get("id") not in valid_ids:
            continue
        dl = it.get("deadline")
        if dl is not None:
            date.fromisoformat(dl)  # raises on a malformed date
        clean.append({"id": it["id"], "deadline": dl, "action": " ".join(str(it.get("action", "")).split())})
    return clean


SCREENING_MD = ROOT / "SCREENING.md"
ITEMS_FILE = HERE / "actions_items.json"  # saved LLM findings per event (deadline, next step)
WINDOW_DAYS = 90  # the Deadlines table looks this far ahead, rolling from today
SNAPSHOT_FILE = HERE / "events_snapshot.json"  # the screened events as of the last full run
CHANGES_FILE = HERE / "actions_changes.json"  # what changed between the last two full runs


def github_slug(text: str) -> str:
    """Approximate GitHub's heading anchor: lowercase, drop punctuation, spaces to hyphens."""
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def heading_anchors() -> dict[str, str]:
    """Map each heading text in SCREENING.md to its anchor (repeated headings get -1, -2 ...)."""
    if not SCREENING_MD.exists():
        return {}
    seen: dict[str, int] = {}
    anchors: dict[str, str] = {}
    for line in SCREENING_MD.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if not m:
            continue
        slug = github_slug(m.group(1))
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        anchors.setdefault(m.group(1), slug if n == 0 else f"{slug}-{n}")
    return anchors


def norm_url(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url.strip().lower()).rstrip("/")


def _day(iso: str | None) -> str:
    if not iso:
        return "TBD"
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def _when(start: str | None, end: str | None) -> str:
    if start and end and start != end:
        a, b = date.fromisoformat(start), date.fromisoformat(end)
        if a.month == b.month and a.year == b.year:
            return f"{a.day}–{b.day} {b.strftime('%b')}"
        return f"{_day(start)} – {_day(end)}"
    return _day(start or end)


def snapshot_of(events: list[dict]) -> dict:
    """The few fields we compare from one run to the next."""
    out = {}
    for e in events:
        m, a = e.get("metadata", {}), e.get("attendance", {})
        out[e["id"]] = {
            "name": m.get("name"), "start": m.get("start"), "end": m.get("end"),
            "city": m.get("city"), "country": m.get("country"),
            "verdict": verdicts.normalize(a.get("verdict")), "technical_fit": a.get("technical_fit"),
            "business_fit": a.get("business_fit"),
            "fit_evidence_level": a.get("fit_evidence_level"),
        }
    return out


def diff_snapshots(old: dict, new: dict, today: str) -> list[dict]:
    """Changes worth a look: new events, events that disappeared before they ended, moved
    dates or places, and changed verdicts or fit."""
    items = []
    for eid, n in new.items():
        o = old.get(eid)
        name = n.get("name") or eid
        if o is None:
            where = ", ".join(x for x in [n.get("city"), n.get("country")] if x) or "TBD"
            items.append({"name": name, "change": f"**New:** {_when(n['start'], n['end'])} · {where} · {n.get('verdict')}"})
            continue
        if (o["start"], o["end"]) != (n["start"], n["end"]):
            items.append({"name": name, "change": f"**Date:** {_when(o['start'], o['end'])} → {_when(n['start'], n['end'])}"})
        if (o["city"], o["country"]) != (n["city"], n["country"]):
            items.append({"name": name, "change": f"**Place:** {o['city'] or o['country'] or 'TBD'} → {n['city'] or n['country'] or 'TBD'}"})
        if o["verdict"] != n["verdict"]:
            items.append({"name": name, "change": f"**Verdict:** {o['verdict']} → {n['verdict']}"})
        for key, label in (("technical_fit", "Technical fit"), ("business_fit", "Business fit")):
            if o[key] != n[key]:
                items.append({"name": name, "change": f"**{label}:** {o[key] or 'unassessed'} → {n[key] or 'unassessed'}"})
        # Older snapshots have no evidence level; only report a change once both runs have one.
        if o.get("fit_evidence_level") and o.get("fit_evidence_level") != n.get("fit_evidence_level"):
            items.append({"name": name, "change": f"**Evidence level:** {o['fit_evidence_level']} → {n.get('fit_evidence_level') or 'unassessed'}"})
    for eid, o in old.items():
        if eid not in new and (o.get("end") or o.get("start") or "9999") >= today:
            items.append({"name": o.get("name") or eid, "change": "**No longer listed** (cancelled, renamed or moved to a new edition?)"})
    return items


def changes_markdown(anchors: dict[str, str]) -> str:
    """The 'Changed since last run' section, from the saved comparison."""
    if not CHANGES_FILE.exists():
        return ""
    data = json.loads(CHANGES_FILE.read_text(encoding="utf-8"))
    since = data.get("since")
    if not since:
        return (f"## Changed since last run\n\n_First snapshot taken on {_day(data.get('ran'))}. "
                "Changes show from the next run._\n")
    head = f"## Changed since last run ({_day(since)})\n\n"
    if not data.get("items"):
        return head + "_No changes._\n"
    rows = []
    for it in data["items"]:
        slug = anchors.get(it["name"])
        name = f"[{it['name']}](SCREENING.md#{slug})" if slug else it["name"]
        rows.append(f"| {name} | {it['change'].replace('|', '/')} |")
    return head + "| Event | Change |\n| :--- | :--- |\n" + "\n".join(rows) + "\n"


def record_changes(events: list[dict]) -> None:
    """Compare with the snapshot from the previous full run, save the result, then replace the snapshot."""
    today = date.today().isoformat()
    new = snapshot_of(events)
    if SNAPSHOT_FILE.exists():
        prev = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
        result = {"since": prev["date"], "ran": today, "items": diff_snapshots(prev["events"], new, today)}
    else:
        result = {"since": None, "ran": today, "items": []}
    CHANGES_FILE.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    SNAPSHOT_FILE.write_text(json.dumps({"date": today, "events": new}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


REC = {verdicts.GO: f"**{verdicts.GO}**", verdicts.GO_SPONSOR: f"**{verdicts.GO_SPONSOR}**", verdicts.MAYBE: verdicts.MAYBE}


def deadlines_markdown(events: list[dict], items: list[dict], tracked: dict, anchors: dict[str, str],
                       today: date) -> str:
    """The Deadlines table, built here so the window is rolling and the order is exact.
    A row is shown if its deadline falls in the next 90 days, or if it is a Go or Go, maybe sponsor event
    starting in the next 90 days with no deadline. Sorted by deadline, else by event start."""
    by_id = {e["id"]: e for e in events}
    limit = date.fromordinal(today.toordinal() + WINDOW_DAYS)
    rows = []
    for it in items:
        ev = by_id.get(it["id"])
        if ev is None:
            continue
        m, a = ev.get("metadata", {}), ev.get("attendance", {})
        if tracked.get("events", {}).get(it["id"], {}).get("status") == "declined":
            continue  # we decided not to go, so no deadline to chase
        rec = REC.get(verdicts.normalize(a.get("verdict")))
        if rec is None:
            continue
        start = m.get("start")
        dl = date.fromisoformat(it["deadline"]) if it.get("deadline") else None
        s_date = date.fromisoformat(start) if start else None
        if dl is not None:
            if not (today <= dl <= limit):
                continue
            when = dl
        else:
            if rec == verdicts.MAYBE or s_date is None or not (today <= s_date <= limit):
                continue
            when = s_date
        slug = anchors.get(m.get("name") or "Untitled")
        name = (m.get("name") or it["id"]).replace("|", "/")
        tag = " · `Tracked`" if tracked.get("events", {}).get(it["id"]) else ""
        name_md = (f"[{name}](SCREENING.md#{slug})" if slug else name) + tag
        place = f" · {m['city']}" if m.get("city") else ""
        rows.append((when, s_date or limit,
                     f"| {name_md} | {_when(start, m.get('end'))}{place} | {rec} | "
                     f"{_day(dl.isoformat()) if dl else '–'} | {it['action'].replace('|', '/')} |"))
    head = (f"## Deadlines and next steps (next {WINDOW_DAYS} days)\n\n"
            "Found automatically in the screened events, soonest first: sorted by deadline, or by event date "
            f"where there is no deadline. Rolling {WINDOW_DAYS} days from today.\n\n")
    if not rows:
        return head + "_Nothing due or coming up in this period._\n"
    rows.sort(key=lambda r: (r[0], r[1]))
    return (head + "| Event | Date & City | Rec | Deadline | Action |\n| :--- | :--- | :--- | :--- | :--- |\n"
            + "\n".join(r[2] for r in rows) + "\n")


def assemble(events: list[dict], items: list[dict]) -> None:
    """Write ACTIONS.md from the saved findings plus the live tracking notes (no LLM needed)."""
    today = date.today()
    tracked = tracking.load()
    events_by_id = {e["id"]: e for e in events}
    anchors = heading_anchors()
    out = (f"# Event Actions\n\n<sub>Updated: {today.isoformat()} · checked {len(events)} screened events; "
           "only those needing attention are listed (all are in SCREENING.md)</sub>\n\n")
    for section in (
        tracking.tracked_events_markdown(tracked, events_by_id, anchors, today),
        deadlines_markdown(events, items, tracked, anchors, today),
        changes_markdown(anchors),
    ):
        if section:
            out += section + "\n"
    OUTPUT_FILE.write_text(out.rstrip() + "\n", encoding="utf-8")


def main() -> None:
    if not EVENTS_JSON.exists():
        raise FileNotFoundError(f"Missing {EVENTS_JSON}. Run build_view.py first.")
    data = json.loads(EVENTS_JSON.read_text(encoding="utf-8"))
    events = data.get("events", [])

    # --assemble: rebuild ACTIONS.md from the saved briefing, e.g. after tracking.json changed
    if "--assemble" in sys.argv:
        items = json.loads(ITEMS_FILE.read_text(encoding="utf-8")) if ITEMS_FILE.exists() else []
        assemble(events, items)
        print(f"Reassembled {OUTPUT_FILE} from {ITEMS_FILE.name}")
        return

    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Missing {PROMPT_FILE}.")
    today = date.today().isoformat()

    if not events:
        ITEMS_FILE.write_text("[]\n", encoding="utf-8")
        record_changes(events)
        assemble(events, [])
        print(f"Wrote empty {OUTPUT_FILE}")
        return

    api_key = os.environ.get("VENICE_INFERENCE_KEY")
    if not api_key:
        raise RuntimeError("VENICE_INFERENCE_KEY environment variable is not set.")

    model = os.environ.get("VENICE_MODEL", DEFAULT_MODEL)
    system_prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    compact_payload = json.dumps(data, ensure_ascii=False)

    from openai import OpenAI  # imported here so --assemble works without the package

    client = OpenAI(api_key=api_key, base_url=VENICE_BASE_URL)
    response = client.chat.completions.create(
        model=model,
        temperature=0.1,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Today's date: {today}\n\n### EVENTS JSON ###\n{compact_payload}",
            },
        ],
        extra_body={
            "venice_parameters": {
                "include_venice_system_prompt": False,
                "strip_thinking_response": True,
                "enable_web_search": "off",
            }
        },
    )

    items = parse_items(response.choices[0].message.content or "", {e["id"] for e in events})
    ITEMS_FILE.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")  # saved so tracking edits can reassemble
    record_changes(events)  # compare with the previous full run, then update the snapshot
    assemble(events, items)
    print(f"Generated {OUTPUT_FILE} ({len(events)} active events)")


if __name__ == "__main__":
    main()
