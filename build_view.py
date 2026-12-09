import json
from pathlib import Path
from urllib.parse import urlencode

VERDICT_COLOR = {
    "Worth attending": "2ea44f",
    "Worth considering for sponsorship": "0969da",
    "Possible": "d29922",
    "Unassessed": "6e7781",
    "Pass for now": "cf222e",
}

FIT_COLOR = {
    "high": "2ea44f",
    "medium": "d29922",
    "low": "cf222e",
}

FIT_BADGE = {
    "high": "🟢 High",
    "medium": "🟡 Medium",
    "low": "🔴 Low",
}


def shield(label: str, message: str, color: str, style: str = "flat-square") -> str:
    params = urlencode({"label": label, "message": message, "color": color, "style": style})
    return f"![{label}: {message}](https://img.shields.io/static/v1?{params})"


def format_fit(value: str | None) -> str:
    if not value:
        return "⚪ Unassessed"
    return FIT_BADGE.get(value.lower(), value.capitalize())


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


def main():
    events_dir = Path("events")
    items = []
    for p in sorted(events_dir.glob("*.json")):
        items.append((p.name, json.loads(p.read_text(encoding="utf-8"))))

    # Sort chronologically by start date (TBD at the bottom)
    items.sort(
        key=lambda item: (
            item[1]["metadata"].get("start") or "9999-99-99",
            item[1]["metadata"].get("name") or "",
        )
    )

    lines = [
        "# Scaleout Event Index\n",
        f"*{len(items)} event(s) tracked — sorted chronologically.*\n",
        "---\n",
    ]

    for filename, r in items:
        m, a = r["metadata"], r["attendance"]
        name = m.get("name") or "Untitled"
        url = m.get("url") or "#"
        verdict = a.get("verdict") or "Unassessed"
        dates = format_dates(m.get("start"), m.get("end"))
        event_type = m.get("type") or "Event"
        country = m.get("country") or "TBD"
        city = m.get("city") or "TBD"
        tech_raw = a.get("technical_fit")
        biz_raw = a.get("business_fit")
        tech_label = (tech_raw or "Unassessed").capitalize()
        biz_label = (biz_raw or "Unassessed").capitalize()

        badges = " ".join([
            shield("Verdict", verdict, VERDICT_COLOR.get(verdict, "6e7781")),
            shield("Tech", tech_label, FIT_COLOR.get((tech_raw or "").lower(), "6e7781")),
            shield("Biz", biz_label, FIT_COLOR.get((biz_raw or "").lower(), "6e7781")),
        ])

        lines.extend([
            f"## {name}\n",
            f"{badges}\n",
            f"**{dates}** · **{event_type}** · **{country}**\n",
            f"{m.get('description') or '-'}\n",
            f"[Event website]({url})\n",
            "<details>",
            "<summary><strong>Full event details &amp; attendance assessment</strong></summary>\n",
            "### Event details\n",
            "| Field | Value |",
            "| --- | --- |",
            f"| Verdict | {verdict} |",
            f"| Start | {m.get('start') or 'TBD'} |",
            f"| End | {m.get('end') or 'TBD'} |",
            f"| Country | {country} |",
            f"| City | {city} |",
            f"| Type | {event_type} |",
            f"| Exhibition | {format_expo(m.get('has_expo'))} |",
            f"| Participation mode | {a.get('participation_mode') or '-'} |\n",
            f"### Technical fit — {format_fit(tech_raw)}\n",
            f"{a.get('technical_fit_evidence') or '-'}\n",
            f"### Business fit — {format_fit(biz_raw)}\n",
            f"{a.get('business_fit_evidence') or '-'}\n",
            "### Access\n",
            f"{a.get('access') or '-'}\n",
            "### Next step to verify\n",
            f"{a.get('next_step_to_verify') or '-'}\n",
            "</details>\n",
            f"<sub>Last checked: {a.get('last_checked') or '-'} · Recheck after: {a.get('recheck_after') or '-'} · [JSON](events/{filename})</sub>\n",
            "---\n",
        ])

    Path("README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated README.md with {len(items)} event(s).")


if __name__ == "__main__":
    main()
