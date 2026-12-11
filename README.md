# Event Index

A small system for finding, screening and following conferences and events that matter for an edge-AI platform (offline and DDIL inference, federated learning, ModelOps; defence, security, space and industry; Sweden and the UK first, then the Nordics, Baltics, EU and NATO).

## Read these

| Page | What it answers |
|---|---|
| [SCREENING.md](SCREENING.md) | All screened upcoming events with a verdict, a fit assessment and the evidence behind it. |
| [ACTIONS.md](ACTIONS.md) | What needs attention now: deadlines, upcoming events and open to-dos. Updated every Monday and emailed. |
| [TRACKING.md](TRACKING.md) | Only the events we are actively following, with status, log and to-dos. |

These pages are generated, so do not edit them by hand. SCREENING comes from `event_screening/events/`. TRACKING comes from `tracking/tracking.json`, which is the one place we write our own notes. ACTIONS combines the two.

## How it fits together

```
event_sources/     where to look                  ->  event_sources/SOURCES.md
event_screening/   wide and automated: read every vetted URL, give a verdict
                                                  ->  SCREENING.md, ACTIONS.md, events.json
tracking/          our notes and to-dos per event ->  TRACKING.md
event_research/    deep and manual: a few events studied properly, ending in a one-page report
```

Each folder has its own README that explains its files and how to run them.
