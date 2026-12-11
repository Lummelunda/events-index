# Tracking

Our own actions and notes per event: what we asked for, what we must remember, and a link to the research report. Kept apart from `../event_screening/events/*.json` because the evaluator rewrites those files on every re-evaluation.

| File | Purpose |
|---|---|
| `tracking.json` | one entry per event id: status, dated log, to-dos, and optional `event_research` link |
| `tracking.py` | validates the file (`python tracking/tracking.py`) and renders the tracking notes used by `../SCREENING.md` and the "Open actions" and "Tracked events" sections of `../ACTIONS.md` |

Edit `tracking.json` on GitHub or ask Claude. `SCREENING.md` and `ACTIONS.md` rebuild automatically. The repo is public, so keep third parties' contact details, prices and internal discussions out of it.
