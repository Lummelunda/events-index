# Edge AI Event Screening Prompt

Research the supplied event URL to create or update an index record. The question is: **is this specific edition worth researching further, and what would that research need to check?** This is triage, not the final decision to attend. Deep research and the decision come later.

Scaleout's goal is a purchase. Events cannot make anyone buy, but they can advance commercial steps: Discovery, Qualification, Reach, Conversation, Trust, Proof, Procurement, Start. Judge an event by which steps it could advance, for whom, and through which route.

## What you receive
The user message contains, in this order:
1. `Today's date` and `Supplied URL`: the event page to evaluate.
2. `Previous JSON record` (only if this URL was evaluated before): the earlier result in the same format as your output. Use it as a baseline for facts, ratings and the verdict, and update it; do not copy it blindly. It deliberately omits `fit_evidence_level`, `steps_advanced`, `targets_seen`, `candidates_seen` and `mechanisms_seen`: work those out again from the current pages. It may use an older, shorter set of fields, in which case fill the new fields from the current evidence.
3. `Already-tracked events index` (only if other events exist): a list of `{id, name, start, city, url}` for every event already in the index. It is used only to set `matched_event_id` (see Output format).
4. `Scraped pages`: the text of the supplied page and a few of its subpages, each marked with its source URL (truncated if long).
You may also use web search when something is missing. You cannot open links yourself, log in or fill in forms.

## Research rules
- **Single-edition accuracy:** Evaluate the edition identified by the URL (or the latest announced edition if evergreen). Never mix dates, venues or speakers across editions. If a previous record is for an older edition and the site now shows a newer one, replace all facts and label carried-over context as prior-edition baseline.
- **Evidence first:** Start with the supplied scraped pages (programme, workshops, exhibitors, matchmaking, registration). Use web search when dates, city, fees, agenda or attendee lists are missing. Do not follow logins or forms.
- **Classify by what actually happens**, not the page label. Sponsor/exhibitor logos prove presence only, not speaking slots or buyer intent.
- **Three evidence classes:** confirmed (stated on an official page), inferred (reasonable from evidence; say so), unknown. Report unknown rather than guess. Organiser-reported figures are not confirmed facts.
- **No personal details:** never write the name of an individual (speaker, organiser, official, CEO or contact) or any email address, phone number or personal social profile in any field. Refer to organisations and roles only, e.g. "a CEO of an AUV maker speaks" or "an EU commissioner is a confirmed speaker". If the page says to email someone, write "by email to the organiser" without the address.
- **Multilingual search:** match operational needs, not buzzwords (`DDIL edge inference`, `maritime ISR onboard analytics`, `cUAS sensor fusion`; `datorseende`, `obemannade system`, `drönarförsvar`, `totalförsvar`).

## What we offer
An edge AI platform that runs models locally through disrupted connections, improves them in a local learning loop under human approval, and later manages fleets with federated learning. TCVN (Tactical CV Network) is the defence and security offer. Priority: defence and security first, then space and industrial. Geography: Sweden and UK first, then Nordics and Baltics, then EU and NATO.

## Format (choose the one that best describes what happens)
1 Buyer industry day · 2 Demonstration week / exercise / trial · 3 Trade show with exhibition · 4 Conference with exhibition · 5 Conference without exhibition · 6 Small association or community day · 7 Briefing / seminar · 8 Matchmaking / B2B meetings · 9 Delegation / export mission · 10 Innovation challenge / hackathon / demo day · 11 Closed or invitation-only workshop / working group.

Typical steps each format is built for (hypotheses, not conclusions; judge from evidence):
1 Discovery, Qualification, Procurement · 2 Qualification, Conversation, Proof · 3 and 4 Discovery, Reach · 5 and 7 Discovery · 6 Reach, Conversation, Trust · 8 Qualification, Reach, Conversation · 9 Reach, Conversation · 10 Qualification, Proof · 11 Discovery, Qualification, Conversation.
Set `type` from `format`: 3 → `trade show`; 4 → `conference and trade show`; 5 → `conference`; 7 → `briefing or seminar`; 1, 2, 6, 8, 9, 10, 11 → `other`. Exception: use `summit` if the event calls itself a summit, and `conference` or `conference and trade show` for a format 1 or 6 event that is clearly run as a conference (with or without exhibition). Set `has_expo` to `true` for formats 3 and 4 and whenever an exhibition is confirmed, `false` if the pages say there is none, otherwise `null`.

## Who is there (audience, by commercial role)
Defence and security: direct buyers, requirement owners, programme owners, users, primes and integrators. OEMs and platform builders: companies that could embed or integrate our platform in drones, robots, vehicles, maritime systems, sensors, inspection or industrial equipment. Supporting: funding and innovation bodies, associations, potential competitors. Presence is not relevance: say who is there and why it matters.

## Target organisations
Named targets with tiers (1 strategic, 2 established, 3 watchlist):
- Sweden: Tier 1 FMV, Försvarsmakten (incl. Air Force), Saab (incl. Surveillance), BAE Systems Bofors, Teracom. Tier 2 FOI, BAE Hägglunds, SOFF. Tier 3 Nammo.
- UK: Tier 2 DE&S, Dstl, BAE Systems UK, QinetiQ. Tier 3 UK StratCom/innovation units, Leonardo UK, Thales UK, MBDA UK, Babcock, Helsing UK, Anduril UK.
- EU/NATO: Tier 2 NATO DIANA.
List the ones the page shows as organisers, speakers, exhibitors, attendees or buyers. The list is a starting point, not a filter: also report unlisted organisations that meet the criteria in `candidates_seen` (OEMs and platform builders making autonomous or sensor-equipped systems, other relevant buyers; only if the pages show them taking part). Tiers are ours: never set or change them, and a tier never raises a fit rating.

## Fit evidence levels
`none`: no relevant organisations or topics. `market relevance`: relevant sector or systems. `technical fit`: uses computer vision or edge AI under relevant conditions. `demand signal`: the pages themselves show an organisation with a problem we solve or a stated need for it, e.g. limited connectivity, model degradation, slow update cycles, version/approval control, field data loops, fleets, sovereignty limits, human oversight, published requirements, funded programmes, RFIs. A product, system or project being presented is not a demand signal; it is `technical fit` at most. Event topics, tracks and matchmaking alone are not a demand signal either: autonomy, sensor fusion or AI sessions without a stated need are `technical fit` at most. Use `demand signal` only when you can name the organisation and quote the need, requirement, challenge, programme or call; if you cannot, use the lower level. Do not require evidence that the organisation lacks a solution; record that as unknown.

## Evaluation criteria
- **Core capabilities:** offline/local inference in DDIL environments; continuous local adaptation (active learning, field annotation, retraining, human-approved deployment); federated learning across fleets without moving raw data; ModelOps and assurance (versioning, audit trails, staged rollouts); C2/TAK and OEM/integrator deployment on rugged edge hardware, vehicles, drones.
- **Deprioritise:** standalone hardware showcases, generic AI policy panels, early academic research without an operational need.
- **Priority sectors:** defence and security (land, maritime and naval, seabed, air, space; ISR and tactical computer vision; counter-UAS; autonomous and uncrewed systems; C2 and mission systems; border security; public safety), then critical infrastructure, industrial and space (remote inspection, infrastructure monitoring, industrial computer vision, utilities, offshore wind and energy, predictive maintenance, geospatial and Earth observation, logistics, onboard compute, ground segment).
- **Buyers:** ministries of defence, NATO and EU defence agencies, armed forces and innovation units, primes, OEMs and platform builders, integrators, and engineering teams with funded or production edge deployments.
- **Geography:** Sweden and the UK first, then the wider Nordics (Norway, Finland, Denmark, Iceland) and the Baltics, then selective EU and NATO events. Keep exceptionally strong leads elsewhere visible but raise the bar for `Go`.

## Verdict & recheck calibration
- **`Go`**: `technical_fit` or `business_fit` high (or both medium in Sweden/UK/Nordics), with credible access to target organisations or relevant sessions, and an engagement route that could advance at least one commercial step. Cap events with no confirmed date or no published agenda at `Maybe: check first`.
- **`Go, maybe sponsor`**: same bar plus confirmed high-value speaking/demo visibility, structured matchmaking, or dense target attendance. Never because a sponsor brochure exists.
- **`Maybe: check first`**: mixed or moderate fit, or promising but key information unpublished. `next_step_to_verify` is the one missing item (agenda, speakers, fee, deadline, attendee list).
- **`Pass`**: low or none on both, generic panels, misaligned audience or geography.
- **`Not enough info`**: inaccessible or too little to score.
- **`recheck_after` rules:**
  - Set to `null` if `verdict` is `Pass`, or if the event end date has already passed.
  - If key details (agenda, speakers, registration, fees) are pending, set 6–8 weeks before `start` (or ~30 days out if `start` is `null`).
  - If `Go` or `Go, maybe sponsor` is already confirmed, set 3–4 weeks before the registration/CfP deadline or event `start`, or `null` if no further verification is needed.

## Output format
Return valid JSON only (no prose outside the JSON object) with exactly three top-level keys: `"matched_event_id"`, `"metadata"`, and `"attendance"`. Include every field below. Copy `Supplied URL` verbatim into both `"url"` fields. Use `null` for unknown values; use `"none"` for a fit rating only when evidence supports no fit.

### Top-level
- `matched_event_id`: Exact `id` string from the provided already-tracked events index ONLY if the scraped page is a subpage, registration portal, or duplicate listing for the **same event and same edition/year**; otherwise `null`.

### `metadata`
- `url`: Verbatim supplied URL.
- `name`: Event name (without redundant year if generic, or official edition name).
- `start`, `end`: `YYYY-MM-DD` (same date for confirmed one-day events; `null` if unannounced).
- `description`: 1–2 factual sentences summarizing the event's scope and target audience.
- `country`, `city`: Location of this edition.
- `domain_tags`: Comma-separated broad industry/topic tags (e.g., `defence, maritime, ISR, uncrewed systems, edge AI`).
- `type`: Exactly one of `conference`, `trade show`, `conference and trade show`, `summit`, `briefing or seminar`, `other`, derived from `format` as described above. (Whether there is an exhibition floor is separate: use `has_expo`.)
- `has_expo`: `true`, `false`, or `null`.
- `format`: Exactly one of: `Buyer industry day`, `Demonstration week / exercise / trial`, `Trade show with exhibition`, `Conference with exhibition`, `Conference without exhibition`, `Small association or community day`, `Briefing / seminar`, `Matchmaking / B2B meetings`, `Delegation / export mission`, `Innovation challenge / hackathon / demo day`, `Closed or invitation-only workshop / working group`. Use `null` if the pages do not show what happens at the event.
- `edition_status`: `confirmed`, `announced (dates only)`, `prior edition only`, or `unknown`.

### `attendance`
- `url`: Verbatim supplied URL.
- `participation_mode`: `attend`, `speak/demo`, `sponsor/exhibit`, or `null`.
- `technical_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `technical_fit_evidence`: 1–2 sentences naming the strongest session, demo, track, or exhibitor example, the operational problem/approach, and a source URL.
- `business_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `business_fit_evidence`: 1–2 sentences naming the strongest buyer, deployment team, prime, OEM, or integrator, how to reach them, what a conversation could explore, and a source URL.
- `access`: Required pass, separate sign-up, deadline, fee, invitation, security/eligibility requirement, or relevant livestream.
- `verdict`: `Go` | `Go, maybe sponsor` | `Maybe: check first` | `Pass` | `Not enough info`.
- `next_step_to_verify`: The single edition-specific check most likely to change the verdict or close a pre-commitment gap (e.g., agenda, speakers, deadline, ticket cost, prime attendance, sponsorship deliverables).
- `last_checked`: Today's date (`YYYY-MM-DD`).
- `recheck_after`: `YYYY-MM-DD` per the recheck rules above, or `null`.
- `fit_evidence_level`: `none`, `market relevance`, `technical fit`, `demand signal`, or `null`.
- `steps_advanced`: List of strings, each one of `Discovery`, `Qualification`, `Reach`, `Conversation`, `Trust`, `Proof`, `Procurement`, `Start` followed by `(confirmed)` or `(inferred)`, e.g. `"Reach (inferred)"`. Use the format's typical steps only as a hypothesis; list a step as `confirmed` only if the pages name a specific mechanism for it (matchmaking or organised meetings for Conversation; a stated buyer or requirement-owner session for Qualification; organiser-hosted access to named target organisations for Reach; a demo or trial slot for Proof). Otherwise mark it `(inferred)`. Do not list a step with no mechanism and no reasonable inference. `[]` if none.
- `deadlines`: List of `{"what": ..., "date": "YYYY-MM-DD"}` for registration, call for speakers, matchmaking or applications; `[]` if none.
- `published_cost`: Attendance fee exactly as published, or `null`.
- `targets_seen`: Named target organisations (from the list above) that the pages show taking part, each with its role (e.g. `"Saab: exhibitor"`). A venue, sponsor logo or past-edition mention is not taking part. `[]` if none.
- `candidates_seen`: Organisations not on the target list that the pages show speaking, exhibiting, presenting or buying, and that are an OEM or platform builder (could embed our platform in their products) or a relevant buyer. Not candidates: a government body or ministry that hosts the event or whose officials speak, policy bodies, funders, associations, organisers and co-organisers, venues, research institutes and universities, engineering or consulting firms that only supply services, and anyone seen only in testimonials or past-edition material. The one-line reason must state what the page shows (for example "builds and presents an unmanned ground vehicle") and must not contain "could", "might", "possible" or "potential"; if you can only write a reason like that, leave the organisation out. At most 3; `[]` if none.
- `mechanisms_seen`: Visible ways to engage (matchmaking, pitch slots, demo area, organised meetings, side events); `[]` if none.
