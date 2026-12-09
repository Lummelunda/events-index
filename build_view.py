import json
from pathlib import Path

VERDICT_ORDER = {
    "Worth attending": 1,
    "Worth considering for sponsorship": 2,
    "Possible": 3,
    "Unassessed": 4,
    "Pass for now": 5,
}


def format_dates(start: str | None, end: str | None) -> str:
    if not start and not end:
        return "TBD"
    if not end or start == end:
        return start or end
    if start and end and start[:7] == end[:7]:
        return f"{start}–{end[8:]}"
    return f"{start or '?'} – {end or '?'}"


def main():
    events_dir = Path("events")
    items = []
    for p in sorted(events_dir.glob("*.json")):
        items.append((p.name, json.loads(p.read_text(encoding="utf-8"))))

    items.sort(
        key=lambda item: (
            VERDICT_ORDER.get(item[1]["attendance"].get("verdict"), 99),
            item[1]["metadata"].get("start") or "9999-99-99",
        )
    )

    lines = [
        "# Scaleout Event Index\n",
        "| Verdict | Event | Dates | Location | Fit (T/B) | Recheck |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for _, r in items:
        m, a = r["metadata"], r["attendance"]
        dates = format_dates(m.get("start"), m.get("end"))
        loc = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
        link = f"[{m.get('name') or 'Untitled'}]({m.get('url')})"
        fit = f"{a.get('technical_fit') or '-'} / {a.get('business_fit') or '-'}"
        lines.append(
            f"| **{a.get('verdict') or 'Unassessed'}** | {link} | {dates} | {loc} "
            f"| {fit} | {a.get('recheck_after') or '-'} |"
        )

    lines.append("\n## Event Details\n")
    for filename, r in items:
        m, a = r["metadata"], r["attendance"]
        name = m.get("name") or "Untitled"
        verdict = a.get("verdict") or "Unassessed"
        dates = format_dates(m.get("start"), m.get("end"))
        loc = ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"

        lines.extend([
            "<details>",
            f"<summary><strong>{verdict}</strong> — {name} ({dates}, {loc})</summary>\n",
            f"- **Description:** {m.get('description') or '-'}",
            f"- **Mode:** `{a.get('participation_mode') or '-'}` | **Type:** `{m.get('type') or '-'}` | **Expo:** `{m.get('has_expo')}`",
            f"- **Technical fit ({a.get('technical_fit') or '-'}):** {a.get('technical_fit_evidence') or '-'}",
            f"- **Business fit ({a.get('business_fit') or '-'}):** {a.get('business_fit_evidence') or '-'}",
            f"- **Access & fees:** {a.get('access') or '-'}",
            f"- **Next step:** {a.get('next_step_to_verify') or '-'}",
            f"- **Checked:** {a.get('last_checked') or '-'} | **Recheck after:** {a.get('recheck_after') or '-'} | [JSON](events/{filename})",
            "\n</details>\n",
        ])

    Path("README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated README.md with {len(items)} event(s).")


if __name__ == "__main__":
    main()
