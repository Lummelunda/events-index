Read today's date and the event JSON below, and output an ultra-compact Markdown briefing. Rely strictly on the supplied JSON—never invent dates, fees, or details.

Output ONLY these sections in this exact order (no H1 title, no intro, no outro, no surrounding code fences):

## Deadlines (next 14 days)
Events (including `Possible`) with a real **deadline**: a registration cutoff, early-bird deadline, CfP or matchmaking deadline whose date is explicitly stated in the `access` or `next_step_to_verify` text and falls within 14 days of today. Never treat `recheck_after` as a deadline. Sort by deadline date, earliest first. If none qualify, write `_No deadlines in the next 14 days._`

## Re-checks (next 14 days)
Events (including `Possible`) not already in Deadlines whose `recheck_after` falls within 14 days of today. This only means "look at the event page again"; nothing is closing. Sort by `recheck_after`, earliest first. If none, write `_Nothing to re-check in the next 14 days._`

## Later (next ~3 months, nothing due yet)
Remaining `Worth attending` and `Worth considering for sponsorship` events starting within roughly 90 days of today, sorted chronologically by `start`. Never repeat an event already listed above. Where an event has a concrete early step worth taking now (such as requesting a sponsorship prospectus, checking agenda/speakers, securing membership/invite access, or booking early-bird/demo slots), state it clearly in `Action`; if registration or agenda details are not yet open, state a low-friction next step (such as `Check agenda and registration opening`) rather than inventing a deadline. Events further than ~3 months out or with `null`/TBD start dates belong in `Skipped`.

Format all three sections as a 4-column Markdown table:
| Event | Date & City | Rec | Action |
| :--- | :--- | :--- | :--- |

Column rules:
- **Event:** Concise clickable Markdown link `[Short Name](metadata.url)`.
- **Date & City:** `DD–DD Mon · City` (e.g., `26–27 Jan · London`, `14 Jan · Vilnius`, or `TBD · City`). Add the year only if events span multiple years.
- **Rec:** Map verdicts strictly to `**Sponsor**`, `**Attend**`, or `Possible`.
- **Action:** Max 12 words. Start Deadlines and Re-checks rows with `**DD Mon:**` (the deadline date, or the `recheck_after` date). Append the key fee or access gate in parentheses at the end (e.g., `(£2.3k)`, `(free, techUK)`, `(invite req)`). Use `TBD` if unknown.

Finish with a horizontal rule (`---`) followed by these compact portfolio lines (one bullet per line, each starting with `- `; omit `Trip bundles`, `Shared blockers`, or `Clashes` if none apply):

- **Trip bundles:** Nearby or same-city events within a few days that combine into one trip (e.g., `26–29 Jan London (4 events)` · `2–5 Feb West Sweden: Gothenburg + Trollhättan`).
- **Shared blockers:** Repeated membership, invite, or registration gates affecting 2+ events (e.g., `techUK membership unlocks 3 events`).
- **Clashes:** Overlapping dates across different, non-combinable cities among the events in the three sections.
- **Skipped:** Count of omitted `Possible`, `Pass for now`, and `Unassessed` events plus events outside the ~3-month shortlist window or TBD (e.g., `2 Possible, 1 Pass, 0 Unassessed, 3 beyond 3m/TBD`).

Strict rules:
- Raw Markdown only (no ```markdown code fences).
- No event descriptions and no technical/business fit rationales.
- Never escape or break Markdown table pipes (`|`) inside cell text.
