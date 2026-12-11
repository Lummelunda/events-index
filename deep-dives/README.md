# Deep dives

A deep dive is a thorough, on-demand analysis of one event, done when it looks promising and we need to decide **whether to go, sponsor or exhibit, how many people to send, and whether to prepare a demo**. It sits beside the automated pipeline and never feeds back into it.

| Layer | Holds | Written by |
|---|---|---|
| `events/*.json` | quick automated verdict | pipeline (overwritten on refresh) |
| `tracking.json` | what we did and must remember | us |
| `deep-dives/<event-id>/notes.md` | **public facts and evidence** gathered for one event | Claude, with us |
| Google Doc (linked from `tracking.json`) | **the one-page report**: honest for/against, recommendation, budget | Claude, with us |

`<event-id>` is the file name of the event in `events/`, without `.json`.

## Why the split
This repository is public. `notes.md` therefore holds only what the organiser publishes. Our judgment, budget and headcount go in the Google Doc, which the management group can read and comment on. Neither file contains contact details (names of organiser staff, emails, phone numbers); those stay on the event's own site. PDFs and other bulky material go in the Google Drive folder, not here.

## Steps
1. **Collect.** Read every page of the event site and every document it links, plus the previous edition for a baseline. Use an honest user agent, never get past logins or bot protection, and note what is blocked.
2. **Record facts** in `notes.md` using the headings below, each fact with its source link and date read.
3. **Find the gaps**, meaning what only the organiser can tell us (sponsor packages, attendee mix, who owns the challenges). Draft the request as a Gmail draft. A person sends it.
4. **Write the one-page report** in Google Doc form (template below), link it from the event's entry in `tracking.json` as `deep_dive`, and record open questions as to-dos.
5. **Update** `notes.md` and the report when answers arrive.

## `notes.md` headings
Snapshot (dates, venue, size, baseline) · Programme and topics · Speakers · Sponsors and partners · Exhibitors and expo · Attendees and matchmaking · Costs and packages · Deadlines · Gaps and requests · Sources read

## One-page report template
1. **Verdict and confidence**: skip, attend, sponsor or exhibit, in one or two sentences.
2. **The case for** (evidence-linked bullets).
3. **The case against** (equally candid; includes what we could not verify).
4. **Recommendation**: who goes and for which days, expo or not, demo or not, rough cost.
5. **Decide by** (deadlines) and **what would change the answer**.
6. **Open questions** for the organiser.
