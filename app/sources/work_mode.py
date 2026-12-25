"""Work out the work mode of a posting."""

import re

from app.schemas.common import WorkMode

# Checked in order: "Hybrid (2 days remote)" is hybrid, not remote
PATTERNS = (
    (WorkMode.HYBRID, re.compile(r"\bhybrid\b", re.IGNORECASE)),
    (WorkMode.REMOTE, re.compile(r"\bremote\b", re.IGNORECASE)),
    (WorkMode.ONSITE, re.compile(r"\b(on-?site|in-office)\b", re.IGNORECASE)),
)

LABELS = {
    "remote": WorkMode.REMOTE,
    "hybrid": WorkMode.HYBRID,
    "onsite": WorkMode.ONSITE,
}


def read_work_mode(label: str | None, location: str) -> WorkMode:
    """Return the work mode a job board states, falling back to the location text."""
    return LABELS.get((label or "").lower().replace("-", "")) or detect_work_mode(location)


def detect_work_mode(location: str) -> WorkMode:
    """Return the work mode a location names, or UNKNOWN if it names none.

    A city alone stays UNKNOWN, since the job may still be hybrid or remote.
    """
    for work_mode, pattern in PATTERNS:
        if pattern.search(location):
            return work_mode
    return WorkMode.UNKNOWN
