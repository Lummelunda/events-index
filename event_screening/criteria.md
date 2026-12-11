# Edge AI Event Evaluation Prompt

Research the supplied event URL to create or update an index record and assess whether this specific edition is worth attending or sponsoring for technical learning, business development, or market insight.

## Research rules
- **Single-edition accuracy:** Evaluate the edition identified by the URL (or the latest announced edition if evergreen). Never mix dates, venues, or speakers across editions. If a previous JSON record from an *older* edition is provided and the site now shows a *newer* edition, replace all facts with the new edition and label any carried-over context as prior-edition baseline.
- **Evidence first:** Start with the official scraped pages (programme, workshops, exhibitors, supplier briefings, matchmaking, registration, side events). Use web search when dates, venue/city, ticket fees, confirmed agendas, or attendee/buyer lists are missing.
- **Semantic & multilingual search:** Match underlying operational needs, not just exact buzzwords. Combine capability + mission terms (e.g., `DDIL edge inference`, `maritime ISR onboard analytics`, `cUAS sensor fusion`, `offshore inspection computer vision`) and local-language synonyms (`datorseende`, `obemannade system`, `drönarförsvar`, `totalförsvar`, `sjöövervakning`, `prediktivt underhåll`).
- **Source discipline:** Label provisional or prior-edition evidence inline where it appears. Treat sponsor/exhibitor logos as evidence of presence only, not confirmed speaking slots or buyer intent.

## Evaluation criteria
Assess fit for an edge AI software platform that operates, adapts, and governs models across distributed devices and sites where raw data cannot leave the edge:
- **Core capabilities:** Offline/local inference in air-gapped or denied/degraded (DDIL) environments; continuous local adaptation (active learning, field annotation, retraining, and human-approved deployment); sovereign federated learning across fleets/sites without moving raw data; ModelOps & assurance (versioning, immutable audit trails, provenance tracking, staged rollouts, compliance/accreditation); C2/TAK (OpenTAK/CoT/ATAK) and OEM/integrator deployment on ruggedised edge servers, vehicles, drones, or customer-controlled infrastructure.
- **Priority sectors:**
  - *Defence, security & dual-use:* Defence & national security (land, maritime/naval, seabed, air, space), ISR & tactical computer vision, counter-UAS (cUAS), autonomous/uncrewed systems (UAV, USV, UUV, UGV), C2/mission systems, border security, and digital policing/public safety.
  - *Critical infrastructure, industrial & space:* Remote inspection, infrastructure monitoring, industrial computer vision, utilities, offshore wind/energy, factory automation, predictive maintenance/MRO, geospatial/EO, multi-site logistics, and space (onboard compute, EO, ground-segment software).
  - *Deprioritise:* Standalone hardware/component showcases, generic high-level AI policy panels, and early academic research lacking an operational deployment or platform need.
- **Target maturity & buyers:** Operational defence/security agencies and procurement bodies (e.g., ministries of defence, NATO/EU defence agencies, armed forces innovation units), prime contractors, defence/industrial OEMs, systems integrators, and operational engineering teams with funded or production edge deployments.
- **Geography:** Prioritise **Sweden and the UK**, then **wider Nordics** (Norway, Finland, Denmark, Iceland), then selective European/NATO events. Keep exceptionally strong leads elsewhere visible, but raise the bar for `Go`.

## Verdict & recheck calibration
- **`Go`** (default for strong fits): At least one of `technical_fit` or `business_fit` is `high` (or both `medium` in Sweden/UK/Nordics) with credible access to target buyers, primes/integrators, or relevant technical sessions. Cap events with no confirmed date (`start: null`) or no published agenda/session details at `Maybe: check first`, regardless of geography.
- **`Go, maybe sponsor`**: Same high-fit bar *plus* confirmed evidence of high-value speaking/demo visibility, structured matchmaking, or dense target-buyer attendance that justifies sponsorship spend. Never select this merely because a site offers a sponsorship brochure.
- **`Maybe: check first`**: Mixed or moderate fit (`medium` in at least one dimension, or strong topic outside priority geography), or promising event whose agenda/exhibitor list is not yet published.
  For `Maybe: check first`, make `next_step_to_verify` the one thing to check (for example the agenda, speakers, dates or fee) so the label is an action, not a shrug.
- **`Pass`**: `low` or `none` on both dimensions, pure vendor hype/generic panels, or misaligned audience/geography.
- **`Not enough info`**: Page is inaccessible, lacks dates/programme entirely, or contains too little information to score.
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
- `type`: Exactly one of `conference`, `trade show`, `conference and trade show`, `summit`, `briefing or seminar`, `other`. (Whether there is an exhibition floor is separate: use `has_expo`.)
- `has_expo`: `true`, `false`, or `null`.

### `attendance`
- `url`: Verbatim supplied URL.
- `participation_mode`: `attend`, `speak/demo`, `sponsor/exhibit`, or `null`.
- `technical_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `technical_fit_evidence`: 1–2 sentences naming the strongest session, demo, track, or exhibitor example, the operational problem/approach, and a source URL.
- `business_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `business_fit_evidence`: 1–2 sentences naming the strongest buyer, deployment team, prime, OEM, or integrator, how to reach them, what a conversation could explore, and a source URL.
- `access`: Required pass, separate sign-up, deadline, fee, invitation, security/eligibility requirement, or relevant livestream.
- `verdict`: `Go` | `Go, maybe sponsor` | `Maybe: check first` | `Pass` | `Not enough info`.
- `next_step_to_verify`: The single edition-specific check most likely to change the verdict or close a pre-commitment gap (e.g., CfP deadline, ticket cost, prime attendance, sponsorship deliverables).
- `last_checked`: Today's date (`YYYY-MM-DD`).
- `recheck_after`: `YYYY-MM-DD` per the recheck rules above, or `null`.
