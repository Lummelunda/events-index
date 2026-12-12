# Event screening

The automated first pass: take every vetted event URL, read it, and give each event a quick verdict. Wide and shallow, so we can look at 40 or more events and see which deserve a closer look (that closer look is in [`../event_research/`](../event_research/README.md)).

| File | Purpose |
|---|---|
| `urls.txt` | the vetted event URLs to screen (events only; where to look for events is in `../event_sources/`). The single-event run adds its URL here automatically, unless the event is already listed. |
| `tracking.json` | **our own notes**: per event a status, dated log, to-dos, things we are waiting for (`waiting`: what, from, asked; flagged after 7 days with no reply) and the research-report link. Edit this one by hand or ask Claude. Keys are the file names in `events/` without `.json` |
| `tracking.py` | validates `tracking.json` (`python event_screening/tracking.py`) and renders the notes used by `../SCREENING.md` and `../ACTIONS.md` |
| `criteria.md` | the system prompt for the evaluation: a compact version of the shared framework in `../event_framework/` (steps, formats, target tiers, fit evidence levels) plus the verdict rules and the JSON the model must return. When you change the framework, update this too |
| `framework.py` | tidies the framework fields (`format`, `steps_advanced`, `deadlines` and so on) in the AI answer before it is saved |
| `refresh.py` | reads each URL (Firecrawl) and evaluates it (LLM); writes `events/<id>.json` |
| `events/` | one JSON per event: metadata plus the attendance assessment and verdict |
| `screening_web_template.html` | the layout of the filter page (edit this to change how it looks) |
| `build_view.py` | builds `events.json` (all screened events in one file), `../SCREENING.md` and the filter page `../screening-web.html` from `events/` and `tracking.json` |
| `actions.py`, `actions_prompt.md` | writes `../ACTIONS.md`: the Tracked events table from `tracking.json`, the Deadlines table (the LLM finds deadlines and next steps; the code filters to the next 90 days and sorts them) and the Changed table |
| `events_snapshot.json`, `actions_changes.json` | the screened events as of the last full run, and what changed since the run before; they feed the "Changed since last run" table |
| `actions_items.json` | the LLM's saved findings per event (deadline, next step), so `actions.py --assemble` can rebuild ACTIONS.md, with the 90-day window moved to today, without calling the LLM |

Hand-edited: `urls.txt`, `criteria.md`, `actions_prompt.md`, `tracking.json`. Generated, do not edit: `events/`, `events.json`, `actions_items.json`, `events_snapshot.json`, `actions_changes.json`.

Run from anywhere; the scripts find their own folder.
```
python event_screening/refresh.py <event_url> [--force]
python event_screening/refresh.py --batch [urls.txt] [--limit N] [--force]
python event_screening/build_view.py
python event_screening/actions.py             # runs the LLM
python event_screening/actions.py --assemble  # no LLM: re-read tracking notes
```
The Monday batch, the single-event run and the screening-page build are GitHub workflows in `.github/workflows/`. `events/*.json` is overwritten on every re-evaluation, so never put notes in it (use `tracking.json`).

The generated pages stay at the repo root so their addresses do not change: `SCREENING.md` and `ACTIONS.md`.
