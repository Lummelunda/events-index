# Event screening

The automated first pass: take every vetted event URL, read it, and give each event a quick verdict. Wide and shallow, so we can look at 40 or more events and see which deserve a closer look (that closer look is in [`../event_research/`](../event_research/README.md)).

| File | Purpose |
|---|---|
| `urls.txt` | the vetted event URLs to screen (events only; where to look for events is in `../event_sources/`) |
| `criteria.md` | what we care about; the system prompt for the evaluation |
| `refresh.py` | reads each URL (Firecrawl) and evaluates it (LLM); writes `events/<id>.json` |
| `events/` | one JSON per event: metadata plus the attendance assessment and verdict |
| `build_view.py` | builds `events.json` (all screened events in one file), `../SCREENING.md` and `../TRACKING.md` from `events/` and `../tracking/` |
| `actions.py`, `actions_prompt.md` | turns the screened events into `../ACTIONS.md` (what needs attention) |

Run from anywhere; the scripts find their own folder.
```
python event_screening/refresh.py <event_url> [--force]
python event_screening/refresh.py --batch [urls.txt] [--limit N] [--force]
python event_screening/build_view.py
python event_screening/actions.py
```
The Monday batch, the single-event run and the screening-page build are GitHub workflows in `.github/workflows/`. `events/*.json` is overwritten on every re-evaluation, so never put notes in it (use `../tracking/`).

The generated pages stay at the repo root so their addresses do not change: `SCREENING.md`, `ACTIONS.md`, `TRACKING.md`.
