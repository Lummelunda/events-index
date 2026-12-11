Read today's date and the event JSON below. For each event that has something to act on, output one item. Rely strictly on the supplied JSON: never invent dates, fees or details.

Output ONLY a JSON array (no intro, no outro, no code fences). Each item has exactly these keys:

- `id`: the event's `id`, copied exactly.
- `deadline`: `YYYY-MM-DD` or `null`. Use a date only if a real deadline is explicitly stated in the `access` or `next_step_to_verify` text: a registration cutoff, early-bird deadline, call-for-papers or matchmaking deadline. Choose the year so the date is on or after today's date. Never use `recheck_after` or the event's own start date as a deadline. If there is no stated deadline, use `null`.
- `action`: what a person should do, at most 12 words, in plain words, starting with a verb. If there is a deadline, the action is what must be done by then. Append the key fee or access gate in parentheses at the end (for example `(£2.3k)`, `(free, techUK account)`, `(invite only)`). If the cost is unknown, leave it out.

Include every event with the verdict `Worth attending`, `Worth considering for sponsorship` or `Possible` that has a stated deadline, and every `Worth attending` or `Worth considering for sponsorship` event that has a concrete early step worth taking now (such as requesting a sponsorship prospectus, checking agenda or speakers, securing membership or invite access, or booking a demo slot). If registration or the agenda is not open yet, use a low-friction step such as `Check agenda and registration opening` rather than inventing a deadline. Leave out events with the verdict `Pass for now` or `Unassessed`, and events with nothing to do.

Example of the format: [{"id": "example-event-2027", "deadline": "2027-01-15", "action": "Book early-bird industry pass (£1.2k)"}, {"id": "other-event-2027", "deadline": null, "action": "Request sponsorship prospectus and full agenda"}]
