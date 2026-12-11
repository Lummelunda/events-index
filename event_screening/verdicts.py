"""The verdict labels, in one place.

A verdict says what to do about an event. Older saved events (and an AI answer that
still uses the old wording) are mapped to the current labels by `normalize`.
"""

GO = "Go"
GO_SPONSOR = "Go, maybe sponsor"
MAYBE = "Maybe: check first"
PASS = "Pass"
NO_INFO = "Not enough info"

ALL = [GO, GO_SPONSOR, MAYBE, PASS, NO_INFO]

LEGACY = {
    "Worth attending": GO,
    "Worth considering for sponsorship": GO_SPONSOR,
    "Possible": MAYBE,
    "Pass for now": PASS,
    "Unassessed": NO_INFO,
}


def normalize(verdict: str | None) -> str:
    """Return the current label for any verdict (old or new); empty becomes NO_INFO."""
    v = (verdict or "").strip()
    return LEGACY.get(v, v) or NO_INFO
