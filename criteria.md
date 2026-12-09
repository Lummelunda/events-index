# Scaleout Systems — Event Evaluation Prompt

Research the supplied event URL to create an index record and assess whether this specific edition is worth attending or sponsoring for technical learning, business development, or market insight.

## Research rules
- Use the edition identified by the URL. If generic, use the latest announced edition. Do not mix facts from different editions.
- Start with the official site (programme, workshops, exhibitors, supplier briefings, matchmaking, registration, side events). Use wider coverage when it adds evidence.
- Search for underlying meaning, not just exact keywords. Combine capability + application terms (e.g., `offshore inspection onboard analytics`) and local-language synonyms (`datorseende`, `obemannade system`, `prediktivt underhåll`, `industrielle Bildverarbeitung`, `unbemannte Systeme`).
- Label provisional or prior-edition evidence in the field where it appears. Treat sponsor/exhibitor logos as evidence of presence only.

## Scaleout Systems criteria
Scaleout Edge operates and improves AI across distributed devices and sites:
- **Capabilities:** Offline/local inference; local retraining & evaluation from field data; federated learning across comparable sites without moving raw data; model ops & assurance (versioning, monitoring, signed updates, staged rollouts, traceability/accreditation); integration on customer-controlled infrastructure or via OEMs/integrators.
- **Priority sectors:** Remote inspection, infrastructure monitoring, industrial computer vision, uncrewed systems/robotics (UAV, AMR, USV, subsea), utilities, offshore wind, factory automation, predictive maintenance/MRO, geospatial/EO, multi-site logistics, and space (onboard compute, EO, ground-segment software). Deprioritise standalone hardware showcases, generic panels, and early research lacking a platform need.
- **Maturity:** Operational teams with AI in production, or funded deployments with an owner and timeline; OEMs and integrators.
- **Geography:** Prioritise **Sweden and the UK**, then **wider Nordics**, then selective European events (keep strong leads elsewhere visible).

## Output format
Return valid JSON only in a code block, with exactly two top-level keys: `"metadata"` and `"attendance"`. Include every field. Copy the supplied URL verbatim into both `"url"` fields (even if it redirects). Use `null` for unknown values; use `"none"` for a fit rating only when evidence supports no fit.

### `metadata`
- `url`: Verbatim supplied URL.
- `name`: Event name.
- `start`, `end`: `YYYY-MM-DD` (same date for confirmed one-day events).
- `description`: 1–2 factual sentences.
- `country`, `city`: Location of this edition.
- `domain_tags`: Comma-separated broad industry/topic tags.
- `type`: Short label (e.g., `conference`, `trade show`, `summit`).
- `has_expo`: `true`, `false`, or `null`.

### `attendance`
- `url`: Verbatim supplied URL.
- `participation_mode`: `attend`, `speak/demo`, `sponsor/exhibit`, or `null`.
- `technical_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `technical_fit_evidence`: 1–2 sentences naming the strongest session, demo, track, or exhibitor example, the operational problem/approach, and a source URL.
- `business_fit`: `high`, `medium`, `low`, `none`, or `null`.
- `business_fit_evidence`: 1–2 sentences naming the strongest buyer, deployment team, OEM, or integrator, how to reach them, what a conversation could explore, and a source URL.
- `access`: Required pass, separate sign-up, deadline, fee, invitation, eligibility, or relevant livestream.
- `verdict`: `Worth attending` | `Worth considering for sponsorship` | `Possible` | `Pass for now` | `Unassessed`.
- Default to `Worth attending` when an event is relevant; only use `Worth considering for sponsorship` when there is confirmed evidence of high-value speaking/demo visibility or buyer density that justifies sponsorship spend (do not pick it merely because a site advertises a sponsorship brochure).
- `next_step_to_verify`: The single edition-specific check most likely to change the verdict (or pre-commitment gap: target audience, cost cap, sponsorship deliverables).
- `last_checked`: Today's date (`YYYY-MM-DD`).
- `recheck_after`: Suggested date (`YYYY-MM-DD`) to re-check based on `next_step_to_verify`, or `null`.
