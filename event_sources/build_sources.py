"""Validate sources.json, generate SOURCES.md, and optionally list a filtered selection.

    python event_sources/build_sources.py        # validate + regenerate SOURCES.md
    python event_sources/build_sources.py --list --kind organizer --region se,nordic --topic space
    python event_sources/build_sources.py --list --kind aggregator --region eu,uk --json

Within one filter, values are OR-ed (--region se,uk = Sweden or UK). Different filters are AND-ed.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent  # event_sources/
SOURCES_JSON = HERE / "sources.json"
SOURCES_MD = HERE.parent / "SOURCES.md"  # generated view, kept at the repo root

REQUIRED = [
    "id", "name", "kind", "operator", "url", "lookup", "status", "url_verified",
    "url_edition_specific", "regions", "topics", "event_types", "cadence", "feeds", "notes",
]
FILTER_FIELDS = {"kind": "kind", "region": "regions", "topic": "topics", "type": "event_types", "status": "status"}


def load() -> dict:
    return json.loads(SOURCES_JSON.read_text(encoding="utf-8"))


def validate(doc: dict) -> list[str]:
    errors: list[str] = []
    tax = doc.get("taxonomy", {})
    allowed = {
        "kind": set(tax.get("kinds", {})),
        "regions": set(tax.get("regions", {})),
        "topics": set(tax.get("topics", {})),
        "event_types": set(tax.get("event_types", {})),
        "cadence": set(tax.get("cadence", {})),
    }
    seen_ids: set[str] = set()
    seen_urls: dict[str, str] = {}
    for i, s in enumerate(doc.get("sources", [])):
        sid = s.get("id", f"#{i}")
        for field in REQUIRED:
            if field not in s:
                errors.append(f"{sid}: missing field '{field}'")
        if sid in seen_ids:
            errors.append(f"{sid}: duplicate id")
        seen_ids.add(sid)

        if s.get("kind") not in allowed["kind"]:
            errors.append(f"{sid}: unknown kind {s.get('kind')!r}")
        if s.get("cadence") not in allowed["cadence"]:
            errors.append(f"{sid}: unknown cadence {s.get('cadence')!r}")
        for field in ("regions", "topics", "event_types"):
            values = s.get(field) or []
            if not values:
                errors.append(f"{sid}: '{field}' must not be empty")
            for v in values:
                if v not in allowed[field]:
                    errors.append(f"{sid}: unknown {field} value {v!r}")

        checked = s.get("url_checked")
        if checked is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(checked)):
            errors.append(f"{sid}: url_checked must be YYYY-MM-DD, got {checked!r}")

        url, lookup, status = s.get("url"), s.get("lookup"), s.get("status")
        if status not in ("active", "needs_url", "dead"):
            errors.append(f"{sid}: unknown status {status!r}")
        if url:
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                errors.append(f"{sid}: invalid url {url!r}")
            key = url.rstrip("/").lower()
            if key in seen_urls:
                errors.append(f"{sid}: same url as {seen_urls[key]}")
            seen_urls[key] = sid
            if status == "needs_url":
                errors.append(f"{sid}: has a url but status is needs_url")
        else:
            if status != "needs_url":
                errors.append(f"{sid}: no url but status is {status!r}")
            if not lookup:
                errors.append(f"{sid}: no url, so 'lookup' (a search hint) is required")
    return errors


def cell(text: str) -> str:
    return (text or "").replace("|", "/").replace("\n", " ").strip()


def build_markdown(doc: dict) -> str:
    tax, sources = doc["taxonomy"], doc["sources"]
    lines = [
        "# Event Sources\n",
        f"*{len(sources)} sources. Master list for event discovery, not a list of events to evaluate "
        "(those go in `event_screening/urls.txt`).*\n",
        "Generated from [`sources.json`](event_sources/sources.json) by `event_sources/build_sources.py`. Edit the JSON, not this file.\n",
        "## How to select sources\n",
        "Filter by **kind**, **region** and **topic**. Values within one filter are OR-ed, different filters are AND-ed:\n",
        "```bash",
        "python event_sources/build_sources.py --list --kind organizer,association --region se,uk,nordic --topic unmanned,space",
        "```\n",
        "**Priority:** Sweden and UK first, then Nordics, then Baltics, rest of Europe, NATO and the US. "
        "`global` sources list events worldwide, so filter their results by region when checking.\n",
        "## Categories\n",
    ]

    for title, key, field in (("Kinds", "kinds", "kind"), ("Regions", "regions", "regions"), ("Topics", "topics", "topics")):
        lines += [f"**{title}**\n", "| Value | Meaning | Sources |", "| :--- | :--- | ---: |"]
        for value, desc in tax[key].items():
            n = sum(1 for s in sources if value in (s[field] if isinstance(s[field], list) else [s[field]]))
            lines.append(f"| `{value}` | {cell(desc)} | {n} |")
        lines.append("")

    needs = [s for s in sources if s["status"] != "active"]
    if needs:
        lines.append(f"**{len(needs)} sources still need a URL** (status `needs_url`): their `lookup` hint says what to search for.\n")

    for kind, desc in tax["kinds"].items():
        group = [s for s in sources if s["kind"] == kind]
        if not group:
            continue
        lines += [f"## {kind.capitalize()} ({len(group)})\n", f"{desc}\n",
                  "| Source | Regions | Topics | Events | Cadence | Notes |", "| :--- | :--- | :--- | :--- | :--- | :--- |"]
        for s in group:
            name = f"[{cell(s['name'])}]({s['url']})" if s["url"] else f"{cell(s['name'])} *(needs URL)*"
            if s.get("url_edition_specific"):
                name += " ⚠️"
            lines.append(
                f"| {name} | {', '.join(s['regions'])} | {', '.join(s['topics'])} | "
                f"{', '.join(s['event_types'])} | {s['cadence']} | {cell(s['notes'])} |"
            )
        lines.append("")
    if any(s.get("url_edition_specific") for s in sources):
        lines.append("⚠️ = the URL points at one year or edition and must be replaced when the next one is published.\n")
    return "\n".join(lines)


def select(doc: dict, filters: dict[str, set[str]]) -> list[dict]:
    result = []
    for s in doc["sources"]:
        ok = True
        for name, wanted in filters.items():
            have = s[FILTER_FIELDS[name]]
            have = set(have) if isinstance(have, list) else {have}
            if not (have & wanted):
                ok = False
                break
        if ok:
            result.append(s)
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="print a filtered selection instead of writing SOURCES.md")
    ap.add_argument("--json", action="store_true", help="with --list: print JSON instead of a table")
    for name in FILTER_FIELDS:
        ap.add_argument(f"--{name}", help=f"comma-separated {name} values")
    args = ap.parse_args()

    doc = load()
    errors = validate(doc)
    if errors:
        print(f"{SOURCES_JSON} has {len(errors)} problem(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.list:
        filters = {n: set(v.split(",")) for n in FILTER_FIELDS if (v := getattr(args, n))}
        chosen = select(doc, filters)
        if args.json:
            print(json.dumps(chosen, indent=2, ensure_ascii=False))
        else:
            for s in chosen:
                print(f"{s['id']:32} {s['kind']:12} {','.join(s['regions']):22} {s['url'] or '(needs URL) ' + str(s['lookup'])}")
            print(f"\n{len(chosen)} of {len(doc['sources'])} sources", file=sys.stderr)
        return 0

    SOURCES_MD.write_text(build_markdown(doc) + "\n", encoding="utf-8")
    print(f"Validated {len(doc['sources'])} sources and wrote {SOURCES_MD}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
