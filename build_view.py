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
