Read today's date and the event JSON below, and output an ultra-compact Markdown briefing. Rely strictly on the supplied JSON—never invent dates, fees, or details.

Output ONLY these sections in this exact order (no H1 title, no intro, no outro, no surrounding code fences):

## Act Now (Deadlines within 14 days)
Include any event (including `Possible`) that has either (a) a real deadline or (b) a re-check date within 14 days of today. Keep the two kinds clearly apart:
- **Deadline** = a registration cutoff, early-bird deadline, CfP or matchmaking deadline whose date is explicitly stated in the `access` or `next_step_to_verify` text. Never treat `recheck_after` as a deadline.
- **Re-check** = the event has no explicit deadline within 14 days, but its `recheck_after` falls within 14 days. This only means "look at the event page again", nothing is closing.
If an event has both, list it once as a Deadline.
Sort all Deadline rows first (earliest date first), then all Re-check rows (earliest date first). If none qualify, write `_No urgent deadlines in the next 14 days._`

## Upcoming Shortlist (Next ~3 months)
Include remaining `Worth attending` and `Worth considering for sponsorship` events starting within roughly 90 days (~3 months) of today, sorted chronologically by `start`. Never repeat an event already listed in Act Now. Where an event in this window has a concrete early step worth taking now (such as requesting a sponsorship prospectus, checking agenda/speakers, securing membership/invite access, or booking early-bird/demo slots), state that action clearly in `Action`; if registration or agenda details are not yet open or due, state a low-friction next step (such as `Check agenda and registration opening`) rather than inventing a deadline. Events further than ~3 months out or with `null`/TBD start dates belong in `Skipped` rather than crowding the near-term shortlist unless an urgent deadline within 14 days puts them in `Act Now`.

Format both sections as a 4-column Markdown table:
| Event | Date & City | Rec | Action |
| :--- | :--- | :--- | :--- |

Column rules:
- **Event:** Concise clickable Markdown link `[Short Name](metadata.url)`.
- **Date & City:** `DD–DD Mon · City` (e.g., `26–27 Jan · London`, `14 Jan · Vilnius`, or `TBD · City`). Add the year only if events span multiple years.
- **Rec:** Map verdicts strictly to `**Sponsor**`, `**Attend**`, or `Possible`.
- **Action:** Max 12 words. Start Act Now rows with `**Deadline DD Mon:**` for real deadlines or `**Re-check DD Mon:**` for re-check dates (DD Mon is the deadline or the `recheck_after` date). Append the key fee or access gate in parentheses at the end (e.g., `(£2.3k)`, `(free, techUK)`, `(invite req)`). Use `TBD` if unknown.

Finish with a horizontal rule (`---`) followed by these compact portfolio lines (one bullet per line, each starting with `- `; omit `Trip bundles`, `Shared blockers`, or `Clashes` if none apply):

- **Trip bundles:** Nearby or same-city events within a few days that combine into one trip (e.g., `26–29 Jan London (4 events)` · `2–5 Feb West Sweden: Gothenburg + Trollhättan`).
- **Shared blockers:** Repeated membership, invite, or registration gates affecting 2+ events (e.g., `techUK membership unlocks 3 events`).
- **Clashes:** Overlapping dates across different, non-combinable cities among Act Now and Upcoming Shortlist events.
- **Skipped:** Count of omitted `Possible`, `Pass for now`, and `Unassessed` events plus events outside the ~3-month shortlist window or TBD (e.g., `2 Possible, 1 Pass, 0 Unassessed, 3 beyond 3m/TBD`).

Strict rules:
- Raw Markdown only (no ```markdown code fences).
- No event descriptions and no technical/business fit rationales.
- Never escape or break Markdown table pipes (`|`) inside cell text.
