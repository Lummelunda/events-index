import datetime
import json
import re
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
    return re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", "-")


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


def build_mermaid_timeline(items: list[tuple[str, dict]]) -> list[str]:
    priority = {"Worth attending", "Worth considering for sponsorship"}
    dated = [
        r for _, r in items
        if r["metadata"].get("start") and r["attendance"].get("verdict") in priority
    ]
    if not dated:
        dated = [r for _, r in items if r["metadata"].get("start")]
    if not dated:
        return []

    lines = [
        "```mermaid",
        "gantt",
        "    title Shortlisted Events Timeline",
        "    dateFormat YYYY-MM-DD",
        "    axisFormat %b %d",
    ]
    for r in dated:
        m = r["metadata"]
        # Mermaid Gantt breaks on colons in task titles
        clean_name = (m.get("name") or "Untitled").replace(":", " -")[:45]
        start = m["start"][:10]
        end = (m.get("end") or start)[:10]
        try:
            d_start = datetime.date.fromisoformat(start)
            d_end = datetime.date.fromisoformat(end)
            days = max(1, (d_end - d_start).days + 1)
        except ValueError:
            continue
        lines.append(f"    {clean_name} : {start}, {days}d")

    lines.append("```\n")
    return lines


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

    # Group by month while preserving chronological order
    months: dict[str, list[tuple[str, dict]]] = {}
    for item in items:
        label = month_label(item[1]["metadata"].get("start"))
        months.setdefault(label, []).append(item)

    jump_links = " · ".join(
        f"[{label}](#{heading_anchor(label)})" for label in months
    )

    lines = [
        "# Event Index\n",
        f"*{len(items)} event(s) tracked — sorted chronologically.*\n",
    ]

    if jump_links:
        lines.append(f"**Jump to:** {jump_links}\n")

    lines.extend(build_mermaid_timeline(items))
    lines.append("---\n")

    for label, month_items in months.items():
        lines.append(f"## {label}\n")

        for filename, r in month_items:
            m, a = r["metadata"], r["attendance"]
            name = m.get("name") or "Untitled"
            url = m.get("url") or "#"
            verdict = a.get("verdict") or "Unassessed"
            start_only = m.get("start") or "TBD"
            full_dates = format_dates(m.get("start"), m.get("end"))
            event_type = m.get("type") or "-"
            country = m.get("country") or "TBD"
            loc = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
            tech_raw = a.get("technical_fit")
            biz_raw = a.get("business_fit")
            tech_label = (tech_raw or "Unassessed").capitalize()
            biz_label = (biz_raw or "Unassessed").capitalize()

            badges = " ".join([
                shield("Verdict", verdict, VERDICT_COLOR.get(verdict, "6e7781")),
                shield("Tech", tech_label, FIT_COLOR.get((tech_raw or "").lower(), "6e7781")),
                shield("Biz", biz_label, FIT_COLOR.get((biz_raw or "").lower(), "6e7781")),
            ])

            meta_line = (
                f"Dates: {full_dates} · Location: {loc} · Type: {event_type} "
                f"· Exhibition: {format_expo(m.get('has_expo'))} "
                f"· Mode: {a.get('participation_mode') or '-'}"
            )
            next_step = linkify(a.get("next_step_to_verify"))

            lines.extend([
                f"### {name}\n",
                f"{badges}\n",
                f"**{start_only}** · **{country}**\n",
                f"{linkify(m.get('description'))}\n",
                f"[Event website]({url})\n",
                "> [!TIP]",
                f"> **Next step to verify:** {next_step}\n",
                "<details>",
                "<summary><strong>Full event details &amp; attendance assessment</strong></summary>\n",
                "```text",
                meta_line,
                "```\n",
                f"#### Technical fit — {tech_label}\n",
                f"{linkify(a.get('technical_fit_evidence'))}\n",
                f"#### Business fit — {biz_label}\n",
                f"{linkify(a.get('business_fit_evidence'))}\n",
                "#### Access\n",
                f"{linkify(a.get('access'))}\n",
                "</details>\n",
                f"<sub>Last checked: {a.get('last_checked') or '-'} · Recheck after: {a.get('recheck_after') or '-'} · [JSON](events/{filename})</sub>\n",
                "---\n",
            ])

    Path("README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated README.md with {len(items)} event(s).")


if __name__ == "__main__":
    main()
