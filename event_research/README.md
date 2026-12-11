# Deep dives

A deep dive is a thorough, on-demand analysis of one event, done when it looks promising and we need to decide **whether to go, sponsor or exhibit, how many people to send, and whether to prepare a demo**. It sits beside the automated pipeline and never feeds back into it.

| Layer | Holds | Written by |
|---|---|---|
| `event_screening/events/*.json` | quick automated verdict | pipeline (overwritten on refresh) |
| `event_screening/tracking.json` | what we did and must remember | us |
| `event_research/<event-id>/notes.md` | **answers to the checklist questions**, evidence and a human-actions list for one event | Claude, with us |
| Google Doc (linked from `event_screening/tracking.json`) | **the one-page report**, made only when the notes are ready: honest for and against, recommendation, budget | Claude, with us |

`<event-id>` is the file name of the event in `event_screening/events/`, without `.json`.

## Why the split
The notes (`notes.md`) are the working material and live in this public repo; they may name Scaleout people and facts but never third parties' personal contact details, secrets or credentials. The Google Doc is the one-page report for the management group to read and comment on, and it is created only after the notes pass the ready check in the playbook. PDFs and other bulky material go in the Google Drive folder, not here.

## What is in this folder
| File | Purpose |
|---|---|
| `PLAYBOOK.md` | the process, question checklist and decision rubric |
| `REPORT_TEMPLATE.md` | format of the one-page Google Doc report |
| `collect.py` | reads a whole event site politely (standard library only) |
| `<event-id>/notes.md` | answers, evidence, human actions and ready check for one event |
| `<event-id>/_raw/` | the collector's output; git-ignored, recreated on demand |

What lives outside this folder is the link from the event: `research_notes` (the notes path) and, when there is a report, `event_research` (the Google Doc), both on the event's entry in `event_screening/tracking.json`. Always add the link when notes exist, even if no report is made; `ACTIONS.md` and `SCREENING.md` then show a "Research notes" link (or "Research report" once a report exists, since the report links to the notes) and the tracking validator warns about unlinked notes. One notes file can serve several events (for example Arctic Defence Week and SecD-Day): link it from each.

## Process
The full process, the question checklist, the decision rubric and the collector are in [PLAYBOOK.md](PLAYBOOK.md). Change the questions or the rubric there and the next deep dive follows. The collector is `collect.py` in this folder.

## `notes.md` layout
Facts grouped under headings, and a table at the end that gives each PLAYBOOK question a status (Found, Not published, Blocked, Ask organiser, Not checked) with where to look.

## One-page report template
1. **Verdict and confidence**: skip, attend, sponsor or exhibit, in one or two sentences.
2. **The case for** (evidence-linked bullets).
3. **The case against** (equally candid; includes what we could not verify).
4. **Recommendation**: who goes and for which days, expo or not, demo or not, rough cost.
5. **Decide by** (deadlines) and **what would change the answer**.
6. **Open questions** for the organiser.
