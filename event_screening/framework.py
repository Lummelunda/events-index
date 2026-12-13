"""Tidy the new framework fields in an AI answer before it is saved.

The screening prompt (`criteria.md`) asks for fields such as `format`, `steps_advanced` and
`deadlines`. The model sometimes returns a string instead of a list, or a label that is not
on the allowed list. This keeps saved events consistent, so the pages never have to guess.
"""

import re

FORMATS = [
    "Buyer industry day",
    "Demonstration week / exercise / trial",
    "Trade show with exhibition",
    "Conference with exhibition",
    "Conference without exhibition",
    "Small association or community day",
    "Briefing / seminar",
    "Matchmaking / B2B meetings",
    "Delegation / export mission",
    "Innovation challenge / hackathon / demo day",
    "Closed or invitation-only workshop / working group",
]
EDITION_STATUS = ["confirmed", "announced (dates only)", "prior edition only", "unknown"]
EVIDENCE_LEVELS = ["none", "market relevance", "technical fit", "demand signal"]
STEPS = ["Discovery", "Qualification", "Reach", "Conversation", "Trust", "Proof", "Procurement", "Start"]
LIST_FIELDS = ["steps_advanced", "deadlines", "targets_seen", "candidates_seen", "mechanisms_seen"]


def _pick(value, allowed):
    """Return the allowed label matching `value` (ignoring case), else None."""
    v = (value or "").strip().lower() if isinstance(value, str) else ""
    for label in allowed:
        if label.lower() == v:
            return label
    return None


def _as_list(value) -> list:
    if value is None or value == "":
        return []
    return value if isinstance(value, list) else [value]


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<![\w/-])(?:\+\d[\d ()-]{7,}\d|0\d{1,3}[ -]\d{2,4}[ -]\d{2,4}(?:[ -]\d{2,4})?)(?![\w/-])")


def scrub(value):
    """Remove email addresses and phone-number-like strings from all text in `value`."""
    if isinstance(value, str):
        value = EMAIL.sub("[email removed]", value)
        return PHONE.sub("[number removed]", value)
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()}
    return value


REDERIVED = ["fit_evidence_level", "steps_advanced", "targets_seen", "candidates_seen", "mechanisms_seen"]


def baseline(record: dict) -> dict:
    """The previous record as the model should see it.

    Judgement lists are left out so the model works them out again from the current pages;
    otherwise it tends to copy earlier answers, including mistakes. Verdict, fit ratings,
    dates and the other facts stay as the baseline.
    """
    out = {**record, "attendance": {k: v for k, v in record.get("attendance", {}).items() if k not in REDERIVED}}
    return out


def normalize(record: dict) -> dict:
    """Fix the framework fields of one record in place and return it."""
    meta = record.setdefault("metadata", {})
    att = record.setdefault("attendance", {})
    meta["format"] = _pick(meta.get("format"), FORMATS)
    meta["edition_status"] = _pick(meta.get("edition_status"), EDITION_STATUS) or "unknown"
    att["fit_evidence_level"] = _pick(att.get("fit_evidence_level"), EVIDENCE_LEVELS)
    for key in LIST_FIELDS:
        att[key] = _as_list(att.get(key))
    att["steps_advanced"] = [
        s for s in (str(x).strip() for x in att["steps_advanced"])
        if s.split(" ")[0] in STEPS
    ]
    att["deadlines"] = [d for d in att["deadlines"] if isinstance(d, dict) and d.get("what")]
    for key in ("targets_seen", "candidates_seen", "mechanisms_seen"):
        att[key] = [str(x).strip() for x in att[key] if str(x).strip()]
    att["candidates_seen"] = att["candidates_seen"][:3]
    if att.get("published_cost") is not None:
        att["published_cost"] = str(att["published_cost"]).strip() or None
    record["metadata"] = scrub(meta)
    record["attendance"] = scrub(att)
    return record
