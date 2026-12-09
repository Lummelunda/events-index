import html
import json
from pathlib import Path

VERDICT_GROUPS = [
    "Worth attending",
    "Worth considering for sponsorship",
    "Possible",
    "Unassessed",
    "Pass for now",
]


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
    grouped: dict[str, list[tuple[str, dict]]] = {v: [] for v in VERDICT_GROUPS}

    for p in sorted(events_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        verdict = data.get("attendance", {}).get("verdict") or "Unassessed"
        if verdict not in grouped:
            grouped[verdict] = []
        grouped[verdict].append((p.name, data))

    total = sum(len(v) for v in grouped.values())
    counts = " · ".join(
        f"**{v}:** {len(items)}" for v, items in grouped.items() if items
    )

    lines = [
        "# Scaleout Event Index\n",
        f"{total} events tracked ({counts})\n" if total else "No events tracked yet.\n",
    ]

    for verdict, items in grouped.items():
        if not items:
            continue

        items.sort(key=lambda item: item[1]["metadata"].get("start") or "9999-99-99")
        lines.append(f"## {verdict} ({len(items)})\n")

        for filename, r in items:
            m, a = r["metadata"], r["attendance"]
            name = html.escape(m.get("name") or "Untitled")
            dates = html.escape(format_dates(m.get("start"), m.get("end")))
            loc = html.escape(
                ", ".join(x for x in [m.get("city"), m.get("country")] if x) or "TBD"
            )
            tech = html.escape(a.get("technical_fit") or "-")
            biz = html.escape(a.get("business_fit") or "-")

            lines.extend([
                "<details>",
                f"<summary><strong>{name}</strong> — {dates} · {loc} · Fit: {tech} / {biz}</summary>\n",
                f"- **Description:** {m.get('description') or '-'}",
                f"- **Mode:** `{a.get('participation_mode') or '-'}` | **Type:** `{m.get('type') or '-'}` | **Expo:** `{m.get('has_expo')}`",
                f"- **Technical fit ({a.get('technical_fit') or '-'}):** {a.get('technical_fit_evidence') or '-'}",
                f"- **Business fit ({a.get('business_fit') or '-'}):** {a.get('business_fit_evidence') or '-'}",
                f"- **Access & fees:** {a.get('access') or '-'}",
                f"- **Next step:** {a.get('next_step_to_verify') or '-'}",
                f"- **Links:** [Event site]({m.get('url') or '#'}) · [JSON](events/{filename}) | **Checked:** {a.get('last_checked') or '-'} | **Recheck:** {a.get('recheck_after') or '-'}",
                "\n</details>\n",
            ])

    Path("README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated README.md with {total} event(s).")


if __name__ == "__main__":
    main()
