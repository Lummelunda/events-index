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

## Process
The full process, the question checklist, the decision rubric and the collector are in [PLAYBOOK.md](PLAYBOOK.md). Change the questions or the rubric there and the next deep dive follows. The collector is `deep_dive_collect.py` in the repo root.

## `notes.md` layout
Facts grouped under headings, and a table at the end that gives each PLAYBOOK question a status (Found, Not published, Blocked, Ask organiser, Not checked) with where to look.

## One-page report template
1. **Verdict and confidence**: skip, attend, sponsor or exhibit, in one or two sentences.
2. **The case for** (evidence-linked bullets).
3. **The case against** (equally candid; includes what we could not verify).
4. **Recommendation**: who goes and for which days, expo or not, demo or not, rough cost.
5. **Decide by** (deadlines) and **what would change the answer**.
6. **Open questions** for the organiser.
