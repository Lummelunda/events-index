import datetime
import html
import json
import re
from pathlib import Path
from urllib.parse import urlencode

VERDICT_COLOR = {
    "Worth attending": "1a7f37",
    "Worth considering for sponsorship": "0969da",
    "Possible": "9a6700",
    "Unassessed": "57606a",
    "Pass for now": "cf222e",
}

VERDICT_ORDER = {
    "Worth attending": 1,
    "Worth considering for sponsorship": 2,
    "Possible": 3,
    "Unassessed": 4,
    "Pass for now": 5,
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


def next_month(dt: datetime.date) -> datetime.date:
    if dt.month == 12:
        return datetime.date(dt.year + 1, 1, 1)
    return datetime.date(dt.year, dt.month + 1, 1)


def build_timeline_svg(items: list[tuple[str, dict]], output_path: Path) -> bool:
    dated = []
    for _, r in items:
        raw_start = r["metadata"].get("start")
        if not raw_start:
            continue
        try:
            dt = datetime.date.fromisoformat(raw_start[:10])
        except ValueError:
            continue
        verdict = r["attendance"].get("verdict") or "Unassessed"
        dated.append((dt, VERDICT_ORDER.get(verdict, 99), verdict, r["metadata"].get("name") or "Untitled"))

    if not dated:
        return False

    dated.sort(key=lambda x: (x[0], x[1]))

    min_dt = datetime.date(dated[0][0].year, dated[0][0].month, 1)
    max_dt = next_month(dated[-1][0])
    total_days = max(1, (max_dt - min_dt).days)

    width = 840
    pad_x = 32
    usable_w = width - 2 * pad_x
    line_h = 12
    row_gap = 16
    x_gap = 7

    def x_pos(d: datetime.date) -> float:
        return pad_x + ((d - min_dt).days / total_days) * usable_w

    # Stack vertical lines when events land on the same or adjacent days
    placed: list[tuple[float, int, str, str, str]] = []
    max_level = 0
    for dt, _, verdict, name in dated:
        x = x_pos(dt)
        level = 0
        while any(abs(x - px) < x_gap and pl == level for px, pl, _, _, _ in placed):
            level += 1
        max_level = max(max_level, level)
        color = f"#{VERDICT_COLOR.get(verdict, '57606a')}"
        tooltip = f"{name} ({dt.isoformat()}) — {verdict}"
        placed.append((x, level, color, tooltip, verdict))

    top_pad = 38
    axis_y = top_pad + (max_level + 1) * row_gap + 8
    height = axis_y + 34

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="Event Timeline">',
        '  <style>',
        '    text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: #8b949e; }',
        '    .month { font-size: 11px; font-weight: 500; }',
        '    .legend { font-size: 10.5px; }',
        '  </style>',
    ]

    # Minimalist legend at top-left
    present_verdicts = sorted({p[4] for p in placed}, key=lambda v: VERDICT_ORDER.get(v, 99))
    lx = pad_x
    for v in present_verdicts:
        color = f"#{VERDICT_COLOR.get(v, '57606a')}"
        svg.append(
            f'  <line x1="{lx}" y1="16" x2="{lx + 10}" y2="16" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round" />'
        )
        svg.append(f'  <text x="{lx + 15}" y="20" class="legend">{html.escape(v)}</text>')
        lx += 26 + len(v) * 6.2

    # Horizontal timeline baseline
    svg.append(
        f'  <line x1="{pad_x}" y1="{axis_y}" x2="{width - pad_x}" y2="{axis_y}" '
        f'stroke="#8b949e" stroke-opacity="0.35" stroke-width="1.5" />'
    )

    # Weekly sub-dividers (every Monday)
    days_to_monday = (7 - min_dt.weekday()) % 7
    wk = min_dt + datetime.timedelta(days=days_to_monday)
    while wk < max_dt:
        if wk.day != 1:
            wx = x_pos(wk)
            svg.append(
                f'  <line x1="{wx:.1f}" y1="{axis_y}" x2="{wx:.1f}" y2="{axis_y + 3}" '
                f'stroke="#8b949e" stroke-opacity="0.25" stroke-width="1" />'
            )
        wk += datetime.timedelta(days=7)

    # Month dividers and labels
    cur = min_dt
    while cur <= max_dt:
        mx = x_pos(cur)
        svg.append(
            f'  <line x1="{mx:.1f}" y1="{axis_y - 4}" x2="{mx:.1f}" y2="{axis_y + 6}" '
            f'stroke="#8b949e" stroke-opacity="0.5" stroke-width="1" />'
        )
        if cur < max_dt:
            label = cur.strftime("%b '%y")
            svg.append(f'  <text x="{mx + 4:.1f}" y="{axis_y + 21}" class="month">{label}</text>')
        cur = next_month(cur)

    # Subtle "Today" marker if today falls inside the timeline window
    today = datetime.date.today()
    if min_dt <= today <= max_dt:
        tx = x_pos(today)
        svg.append(
            f'  <line x1="{tx:.1f}" y1="{top_pad}" x2="{tx:.1f}" y2="{axis_y}" '
            f'stroke="#8b949e" stroke-opacity="0.5" stroke-width="1" stroke-dasharray="3,3" />'
        )

    # Event vertical lines
    for x, level, color, tooltip, _ in placed:
        y_bottom = axis_y - 8 - level * row_gap
        y_top = y_bottom - line_h
        svg.append(
            f'  <line x1="{x:.1f}" y1="{y_top:.1f}" x2="{x:.1f}" y2="{y_bottom:.1f}" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round">'
            f'<title>{html.escape(tooltip)}</title></line>'
        )

    svg.append("</svg>\n")
    output_path.write_text("\n".join(svg), encoding="utf-8")
    return True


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

    has_timeline = build_timeline_svg(items, Path("timeline.svg"))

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

    if has_timeline:
        lines.append("![Event Timeline](timeline.svg)\n")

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
                shield("Verdict", verdict, VERDICT_COLOR.get(verdict, "57606a")),
                shield("Tech", tech_label, FIT_COLOR.get((tech_raw or "").lower(), "57606a")),
                shield("Biz", biz_label, FIT_COLOR.get((biz_raw or "").lower(), "57606a")),
            ])

            meta_line = (
                f"{full_dates} · {loc} · Type: {event_type} "
                f"· Exhibition: {format_expo(m.get('has_expo'))}"
            )
            next_step = linkify(a.get("next_step_to_verify"))

            lines.extend([
                f"### {name}\n",
                f"{badges}\n",
                f"**{start_only}** · **{country}**\n",
                f"{linkify(m.get('description'))}\n",
                f"[Event website]({url})\n",
                "<details>",
                "<summary><strong>Full event details &amp; attendance assessment</strong></summary>\n",
                f"{meta_line}\n",
                f"#### Technical fit — {tech_label}\n",
                f"{linkify(a.get('technical_fit_evidence'))}\n",
                f"#### Business fit — {biz_label}\n",
                f"{linkify(a.get('business_fit_evidence'))}\n",
                "#### Access\n",
                f"{linkify(a.get('access'))}\n",
                f"> **Next step to verify:** {next_step}\n",
                "</details>\n",
                f"<sub>Last checked: {a.get('last_checked') or '-'} · Recheck after: {a.get('recheck_after') or '-'} · [JSON](events/{filename})</sub>\n",
                "---\n",
            ])

    Path("README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated README.md and timeline.svg with {len(items)} event(s).")


if __name__ == "__main__":
    main()
