# Event sources

The master list of places to look for events: aggregators, organisers, associations and government calendars. It is for discovery. It does not list events to screen; those go in [`../event_screening/urls.txt`](../event_screening/urls.txt).

| File | Purpose |
|---|---|
| `sources.json` | the list, with kind, regions, topics, event types and cadence for each source |
| `build_sources.py` | validates `sources.json`, writes `../SOURCES.md`, and filters a selection |

```
python event_sources/build_sources.py                  # validate and regenerate SOURCES.md
python event_sources/build_sources.py --list --kind organizer --region se,nordic --topic space
```
`../SOURCES.md` is the generated, readable version. Edit the JSON, not the markdown. A workflow validates and rebuilds it on every change to `sources.json`.
