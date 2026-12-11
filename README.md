# Event Index

A small system for finding, screening and following conferences and events that matter for an edge-AI platform (offline and DDIL inference, federated learning, ModelOps; defence, security, space and industry; Sweden and the UK first, then the Nordics, Baltics, EU and NATO).

## Read these

| Page | What it answers | Where it comes from |
|---|---|---|
| [SCREENING.md](SCREENING.md) | All screened upcoming events with a verdict, a fit assessment and the evidence behind it. | Generated from `event_screening/events/`. Do not edit by hand. |
| [ACTIONS.md](ACTIONS.md) | What needs attention now: deadlines, upcoming events and open to-dos. Updated every Monday and emailed. | Generated from the screened events and `tracking/tracking.json`. Do not edit by hand. |
| [TRACKING.md](TRACKING.md) | Only the events we are actively following, with status, log and to-dos. | Generated from `tracking/tracking.json`, which is edited by hand (the one place we write our own notes). |

## How it fits together

```
event_sources/     where to look                  ->  event_sources/SOURCES.md
event_screening/   wide and automated: read every vetted URL, give a verdict
                                                  ->  SCREENING.md, ACTIONS.md, events.json
tracking/          our notes and to-dos per event ->  TRACKING.md
event_research/    deep and manual: a few events studied properly, ending in a one-page report
```

Each folder has its own README that explains its files and how to run them. The three pages above are generated, so change the inputs in the folders rather than the pages.
