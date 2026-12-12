# Event Index

A small system for finding, screening and following conferences and events that matter for an edge-AI platform (offline and DDIL inference, federated learning, ModelOps; defence, security, space and industry; Sweden and the UK first, then the Nordics, Baltics, EU and NATO).

## Read these

| Page | What it answers |
|---|---|
| [SCREENING.md](SCREENING.md) | All screened upcoming events with a verdict, a fit assessment and the evidence behind it. |
| [Filter page](https://lummelunda.github.io/events-index/screening-web.html) | The same events as SCREENING.md with filters (verdict, business fit, technical fit, country, month, type, tracked) and sorting. |
| [ACTIONS.md](ACTIONS.md) | What needs attention now: the events we track (next steps, what we are waiting for), deadlines and next steps in the coming 90 days, and what changed since the last run. Updated every Monday and emailed. |

These pages are generated, so do not edit them by hand. SCREENING and the filter page come from `event_screening/events/`. ACTIONS combines the automatic deadline list with our own notes from `event_screening/tracking.json`, which is the one place we write notes.

## How it fits together

```
event_sources/     where to look                  ->  event_sources/SOURCES.md
event_screening/   wide and automated: read every vetted URL, give a verdict; also holds our
                   own notes per event (tracking.json)
                                                  ->  SCREENING.md, ACTIONS.md, events.json
event_research/    deep and manual: a few events studied properly, ending in a one-page report
event_framework/   shared reference for both stages: commercial steps, event formats, problem
                   signals, target organisations
```

Each folder has its own README that explains its files and how to run them.

<sub>Repo log: [events-index log](https://docs.google.com/document/d/1qTNLftmZYUQNdXVWCKZ6DU6CHEcvZ6xcyulv_C4QkEc/edit).</sub>
