# Deep dive playbook

How we analyse one event in depth. It is written so the process is the same every time and can be tweaked: change the questions or the rubric here, and the next deep dive follows.

**Principle: questions first.** We decide what we need to know (the checklist below), then look for it. Every question ends with a status, so a gap is visible instead of silently missing.

Status words: **Found** (with source link and date), **Not published** (we looked, the site does not say), **Blocked** (site refuses scripts or needs a login; we do not work around it), **Ask organiser** (only they can tell us).

## 1. Collect
Run the collector, which reads a site the way a polite visitor would (honest user agent, obeys robots.txt, one request per second, same site only, capped number of pages):

```
python event_research/collect.py https://example.org/ --id <event-id> [--max-pages 120]
```

It writes, under `event_research/<event-id>/_raw/` (not committed): one text file per page, every linked PDF or document downloaded and converted to text where possible, and `index.md` listing what was read, what failed and what was skipped. Then, by hand or with Claude:
- read `_raw/index.md` and the pages that matter;
- do a few searches for third-party material (organiser's past edition, press, sponsor announcements, LinkedIn posts), noting each source;
- check the **previous edition** for a baseline (size, exhibitors, speakers).

## 2. Answer the checklist
Record each answer in `notes.md` as: question number, answer, status, source link.

**A. Substance and fit**
- A1. Which sessions, tracks or exhibitor themes touch our field (edge AI, offline or DDIL inference, federated learning, ModelOps; defence, security, space, industrial)?
- A2. Who sets the agenda and defines needs (requirement owners, authorities, primes)? Are there open calls, challenges or competitions we could answer?

**B. Who is there**
- B1. Speakers: name, organisation, role. Mark each as buyer or authority, prime, competitor, potential partner, academic or other.
- B2. Sponsors and partners, by tier.
- B3. Exhibitors (and last edition's list).
- B4. Attendee numbers and mix (buyers versus suppliers versus academia). Last edition as baseline.
- B5. Are decision makers and budget holders present, or mainly suppliers selling to each other?

**C. Ways to take part, and price**
- C1. Attendance fees and tiers.
- C2. Exhibition packages: size, price, inclusions, availability.
- C3. Sponsorship packages and what they actually buy (slot, logo, access to named people).
- C4. Speaking: call for speakers, deadline, whether a slot is paid for.
- C5. Matchmaking, meeting app, side events, hackathons, challenge rooms.
- C6. Extra costs (dinners, receptions).

**D. Practicalities**
- D1. Dates, venue, travel and accommodation.
- D2. Every deadline (registration, matchmaking, speaker call, early-bird).
- D3. Access conditions: invite only, nationality or clearance limits, vetting.

**E. Reliability**
- E1. Last edition's outcomes and independent coverage.
- E2. Who organises, and their track record.
- E3. Anything that contradicts the event's own description.

## 3. Human actions list
Everything marked **Ask organiser**, **Blocked** or needing a login or form becomes a line in an "Actions for a human" list at the end of `notes.md`: what to do (email, fill in a form, phone, ask a colleague), who or where, what answer we need, and which question it fills. Claude does not send anything and does not draft emails unless asked. Record that an action was taken in `event_screening/tracking.json`, and write the answer into the notes when it arrives.

## 4. Decide with the rubric
These are starting rules, meant to be tweaked.
- **Attend** if A1 is met by at least one session or meeting track we would not otherwise see, and B5 shows buyers or authorities present. Otherwise skip, or send one person for a specific meeting.
- **Days:** only the days where something in A or B applies.
- **Headcount:** one person per valuable activity that runs at the same time, up to the number we can brief. Add an engineer only if there is a technical session or meeting to answer.
- **Exhibit** only if B5 shows buyers present and C2 is available and affordable. Add booth staff beyond the number attending sessions only if the expo is a main meeting place.
- **Demo** only if it can be shown in about five minutes to a named audience.
- **Sponsor** only if a package buys a speaking slot or access to named buyers (C3, C4).
- State **confidence** (low, medium, high) and **what would change the answer**.

## 5. Ready check (gate before any report)
The notes come first. We write the report only when the notes are good enough, because an incomplete report wastes everyone's time. Ready means:
- every question in A, B, C and D has a status other than **Not checked**, and E is either done or deliberately skipped (say why);
- the unanswered ones are few and none of them decides the outcome (a decisive gap is resolved first, or the verdict says "cannot decide until X");
- the Human actions list is written;
- the rubric in step 4 can be applied and a confidence level stated.

Claude reports the result of this check to you. A person says "create the report"; until then no Google Doc is made.

## 6. Write the one-page report
Use the fixed format in [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md): one page, about 400 words, honest for and against, built as a Google Doc and linked from the event's entry in `event_screening/tracking.json` as `event_research`. Heavy material (PDFs) goes in the Drive folder next to the Doc.

## 7. Link the research from the event (always)
Whenever there are research notes, even if no report is ever made, link them from the event listing, so the pages and the people reading them can find the research:
- put the notes path in `research_notes` on the event's entry in `event_screening/tracking.json` (for a combined run, on each event it covers);
- if there is a Google Doc report, put its URL in `event_research`.

`ACTIONS.md` (Tracked events) and `SCREENING.md` (under the event) then show a "Research notes" link, or a "Research report" link instead once a report exists (the report links to the notes). `python event_screening/tracking.py` warns about any `notes.md` that no event links to, and the build workflow shows that warning on its run page.

## Rules
- Honest user agent only. Do not get past bot protection or logins; mark such pages **Blocked**.
- The notes live in this public repo. They may name Scaleout people and facts. They must not contain third parties' personal contact details (organiser staff emails, phone numbers), secrets or credentials.
- Say plainly what was not checked.
