Read today's date and the event JSON below, and output an ultra-compact Markdown briefing. Rely strictly on the supplied JSON—never invent dates, fees, or details.

Output ONLY these sections in this exact order (no H1 title, no intro, no outro, no surrounding code fences):

## Act Now (Deadlines within 14 days)
Include any event (including `Possible`) with a registration cutoff, early-bird deadline, CfP/matchmaking deadline, or `recheck_after` within 14 days of today (scan `access` and `next_step_to_verify` text too). Sort by earliest deadline first. If none qualify, write `_No urgent deadlines in the next 14 days._`

## Upcoming Shortlist
Include remaining `Worth attending` and `Worth considering for sponsorship` events, sorted chronologically by `start` (`null`/TBD at bottom). Never repeat an event already listed in Act Now.

Format both sections as a 4-column Markdown table:
| Event | Date & City | Rec | Action |
| :--- | :--- | :--- | :--- |

Column rules:
- **Event:** Concise clickable Markdown link `[Short Name](metadata.url)`.
- **Date & City:** `DD–DD Mon · City` (e.g., `26–27 Jan · London`, `14 Jan · Vilnius`, or `TBD · City`). Add the year only if events span multiple years.
- **Rec:** Map verdicts strictly to `**Sponsor**`, `**Attend**`, or `Possible`.
- **Action:** Max 12 words. Start Act Now rows with `**By DD Mon:**`. Append the key fee or access gate in parentheses at the end (e.g., `(£2.3k)`, `(free, techUK)`, `(invite req)`). Use `TBD` if unknown.

Finish with a horizontal rule (`---`) followed by these compact portfolio lines (1 line each; omit `Trip bundles`, `Shared blockers`, or `Clashes` if none apply):

**Trip bundles:** Nearby or same-city events within a few days that combine into one trip (e.g., `26–29 Jan London (4 events)` · `2–5 Feb West Sweden: Gothenburg + Trollhättan`).
**Shared blockers:** Repeated membership, invite, or registration gates affecting 2+ events (e.g., `techUK membership unlocks 3 events`).
**Clashes:** Overlapping dates across different, non-combinable cities among Act Now and Upcoming Shortlist events.
**Skipped:** Count of omitted `Possible`, `Pass for now`, and `Unassessed` events (e.g., `2 Possible, 1 Pass, 0 Unassessed`).

Strict rules:
- Raw Markdown only (no ```markdown code fences).
- No event descriptions and no technical/business fit rationales.
- Never escape or break Markdown table pipes (`|`) inside cell text.
