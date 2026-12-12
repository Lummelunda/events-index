import datetime
import json
import re
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent  # event_screening/
ROOT = HERE.parent  # repo root
import tracking
import verdicts

VERDICT_COLOR = {
    verdicts.GO: "1a7f37",
    verdicts.GO_SPONSOR: "0969da",
    verdicts.MAYBE: "9a6700",
    verdicts.NO_INFO: "57606a",
    verdicts.PASS: "cf222e",
}

FIT_COLOR = {
    "high": "1a7f37",
    "medium": "9a6700",
    "low": "cf222e",
}


def shield(label: str, message: str, color: str, style: str = "flat-square") -> str:
    params = urlencode({"label": label, "message": message, "color": color, "style": style})
    return f"![{label}: {message}](https://img.shields.io/static/v1?{params})"


def format_dates(start: str | None, end: str | None) -> str:
    if not start and not end:
        return "TBD"
    if not end or start == end:
        return start or end
    return f"{start or '?'} to {end or '?'}"


def format_expo(value: object) -> str:
    if value is True:
        return "Yes"
    if value is False:
        return "No"
    return "Unknown"


def month_label(start: str | None) -> str:
    if not start:
        return "Date TBD"
    try:
        dt = datetime.date.fromisoformat(start[:10])
        return dt.strftime("%B %Y")
    except ValueError:
        return "Date TBD"


def heading_anchor(text: str) -> str:
    """GitHub's heading anchor: lowercase, keep letters (also å ä ö é), digits, hyphens and underscores."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def linkify(text: str | None) -> str:
    if not text:
        return "-"
    counter = 0

    def repl(match: re.Match) -> str:
        nonlocal counter
        if match.group("md"):
            return match.group("md")
        url = match.group("url")
        trailing = ""
        while url and url[-1] in ".,;:!?)":
            if url[-1] == ")" and url.count("(") >= url.count(")"):
                break
            trailing = url[-1] + trailing
            url = url[:-1]
        counter += 1
        return f"[{counter}]({url}){trailing}"

    pattern = r"(?P<md>\[[^\]]+\]\(https?://[^\s)]+\))|(?P<url>https?://[^\s<>]+)"
    return re.sub(pattern, repl, text)


def is_past(record: dict, today: str) -> bool:
    meta = record.get("metadata", {})
    end_or_start = (meta.get("end") or meta.get("start") or "")[:10]
    return bool(end_or_start and end_or_start < today)


def framework_block(m: dict, a: dict) -> str:
    """The event-framework details (format, evidence level, steps, deadlines, targets), if any."""
    rows = []
    if m.get("format"):
        rows.append(f"- **Format:** {m['format']}")
    if m.get("edition_status") and m["edition_status"] != "unknown":
        rows.append(f"- **Edition:** {m['edition_status']}")
    if a.get("fit_evidence_level"):
        rows.append(f"- **Evidence of fit:** {a['fit_evidence_level']}")
    if a.get("steps_advanced"):
        rows.append(f"- **Commercial steps it could advance:** {', '.join(a['steps_advanced'])}")
    if a.get("published_cost"):
        rows.append(f"- **Published cost:** {a['published_cost']}")
    if a.get("deadlines"):
        rows.append("- **Deadlines:** " + "; ".join(f"{d.get('what')} ({d.get('date') or 'date unknown'})" for d in a["deadlines"]))
    if a.get("targets_seen"):
        rows.append(f"- **Target organisations seen:** {'; '.join(a['targets_seen'])}")
    if a.get("candidates_seen"):
        rows.append(f"- **New candidates:** {'; '.join(a['candidates_seen'])}")
    if a.get("mechanisms_seen"):
        rows.append(f"- **Ways to engage:** {'; '.join(a['mechanisms_seen'])}")
    return ("#### Framework\n\n" + "\n".join(rows) + "\n") if rows else ""


GITHUB_BLOB = "https://github.com/Lummelunda/events-index/blob/main"


def type_label(raw: str | None) -> str:
    """Fold the AI's free-text event type into a short, fixed set of labels."""
    t = (raw or "").lower()
    if not t:
        return ""
    show = any(w in t for w in ("trade show", "trade fair", "expo", "exhibition"))
    talks = any(w in t for w in ("conference", "congress", "symposium", "forum"))
    if show and talks:
        return "conference and trade show"
    if show:
        return "trade show"
    if "summit" in t and "conference" not in t:
        return "summit"
    if talks or "summit" in t:
        return "conference"
    if any(w in t for w in ("briefing", "seminar", "workshop", "webinar", "roundtable")):
        return "briefing or seminar"
    return "other"


def write_filter_page(items: list, tracked: dict, today: str) -> None:
    """Write screening-web.html: the events of SCREENING.md as a filterable table (needs no server)."""
    rows = []
    seen_anchors: dict[str, int] = {}
    for filename, r in items:
        m, a = r["metadata"], r["attendance"]
        track = tracked.get(filename.removesuffix(".json"))
        name = m.get("name") or "Untitled"
        anchor = heading_anchor(name)
        n_seen = seen_anchors.get(anchor, 0)
        seen_anchors[anchor] = n_seen + 1
        if n_seen:
            anchor = f"{anchor}-{n_seen}"
        place = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
        verdict = verdicts.normalize(a.get("verdict"))
        rows.append({
            "name": name,
            "url": m.get("url") or "",
            "details": f"{GITHUB_BLOB}/SCREENING.md#{anchor}",
            "start": m.get("start") or "",
            "end": m.get("end") if m.get("end") and m.get("end") != m.get("start") else "",
            "month": month_label(m.get("start")),
            "place": m.get("country") or "TBD",
            "country": m.get("country") or "",
            "tags": [t.strip() for t in (m.get("domain_tags") or "").split(",") if t.strip()],
            "type": type_label(m.get("type")),
            "format": m.get("format") or "",
            "level": a.get("fit_evidence_level") or "",
            "verdict": verdict,
            "biz": (a.get("business_fit") or "").capitalize(),
            "tech": (a.get("technical_fit") or "").capitalize(),
            "tracked": tracking.status_label(track) if track else "",
            "search": " ".join(
                str(x) for x in [name, place, m.get("country"), m.get("type"), m.get("format"), m.get("domain_tags"), m.get("description")] if x
            ).lower(),
        })
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    html = (HERE / "screening_web_template.html").read_text(encoding="utf-8")
    html = (
        html.replace("__UPDATED__", today)
        .replace("__SCREENING_URL__", f"{GITHUB_BLOB}/SCREENING.md")
        .replace("__DATA__", data)
    )
    (ROOT / "screening-web.html").write_text(html, encoding="utf-8")


def main():
    today = datetime.date.today().isoformat()
    events_dir = HERE / "events"
    items = []
    for p in sorted(events_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        if not is_past(data, today):
            items.append((p.name, data))

    # Sort chronologically by start date (TBD at the bottom)
    items.sort(
        key=lambda item: (
            item[1]["metadata"].get("start") or "9999-99-99",
            item[1]["metadata"].get("name") or "",
        )
    )

    # Export combined JSON for LLM / external consumption
    combined = {
        "generated_at": today,
        "count": len(items),
        "events": [
            {"id": filename.removesuffix(".json"), **data}
            for filename, data in items
        ],
    }
    (HERE / "events.json").write_text(
        json.dumps(combined, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Group by month while preserving chronological order
    months: dict[str, list[tuple[str, dict]]] = {}
    for item in items:
        label = month_label(item[1]["metadata"].get("start"))
        months.setdefault(label, []).append(item)

    # Drop the year from link text when every month falls in the same year
    years = {l.rsplit(" ", 1)[-1] for l in months if l.rsplit(" ", 1)[-1].isdigit()}
    def link_text(label: str) -> str:
        head, _, tail = label.rpartition(" ")
        return head if len(years) == 1 and tail.isdigit() else label

    jump_links = " · ".join(
        f"[{link_text(label)}](#{heading_anchor(label)})" for label in months
    )

    tracked = tracking.load().get("events", {})

    lines = [
        "# Event Screening\n",
        f"*{len(items)} upcoming {'event' if len(items) == 1 else 'events'}*\n",
    ]

    if jump_links:
        lines.append(f"{jump_links}\n")

    lines.append("---\n")

    for label, month_items in months.items():
        lines.append(f"## {label}\n")

        for filename, r in month_items:
            m, a = r["metadata"], r["attendance"]
            name = m.get("name") or "Untitled"
            url = m.get("url") or "#"
            verdict = verdicts.normalize(a.get("verdict"))
            start_only = m.get("start") or "TBD"
            full_dates = format_dates(m.get("start"), m.get("end"))
            event_type = type_label(m.get("type")) or "-"
            country = m.get("country") or "TBD"
            loc = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
            tech_raw = a.get("technical_fit")
            biz_raw = a.get("business_fit")
            tech_label = (tech_raw or "Unassessed").capitalize()
            biz_label = (biz_raw or "Unassessed").capitalize()

            badges = " ".join([
                shield("Verdict", verdict, VERDICT_COLOR.get(verdict, "57606a")),
                shield("Tech", tech_label, FIT_COLOR.get((tech_raw or "").lower(), "57606a")),
                shield("Biz", biz_label, FIT_COLOR.get((biz_raw or "").lower(), "57606a")),
            ])

            meta_line = (
                f"{full_dates} · {loc} · Type: {event_type} "
                f"· Exhibition: {format_expo(m.get('has_expo'))}"
            )
            next_step = linkify(a.get("next_step_to_verify"))
            framework_md = framework_block(m, a)

            track = tracked.get(filename.removesuffix(".json"))
            track_md = tracking.readme_block(track) if track else None

            lines.extend([
                f"### {name}\n",
                f"{badges}\n",
                f"**{start_only}** · **{country}** · [Event website]({url})\n",
                *([f"{track_md}"] if track_md else []),
                f"{linkify(m.get('description'))}\n",
                "<details>",
                "<summary><strong>Full event details &amp; attendance assessment</strong></summary>\n",
                f"{meta_line}\n",
                f"#### Technical fit — {tech_label}\n",
                f"{linkify(a.get('technical_fit_evidence'))}\n",
                f"#### Business fit — {biz_label}\n",
                f"{linkify(a.get('business_fit_evidence'))}\n",
                "#### Access\n",
                f"{linkify(a.get('access'))}\n",
                *([framework_md] if framework_md else []),
                f"> **Next step to verify:** {next_step}\n",
                "</details>\n",
                f"<sub>Last checked: {a.get('last_checked') or '-'} · Recheck after: {a.get('recheck_after') or '-'} · [JSON](event_screening/events/{filename})</sub>\n",
                "---\n",
            ])

    (ROOT / "SCREENING.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_filter_page(items, tracked, today)
    print(f"Generated SCREENING.md, screening-web.html and events.json with {len(items)} upcoming event(s).")


if __name__ == "__main__":
    main()
