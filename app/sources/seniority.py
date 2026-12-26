"""Work out the seniority of a posting from its title."""

import re

from app.schemas.common import Seniority


def _words(*phrases: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{'|'.join(phrases)})\b", re.IGNORECASE)


# Checked in order, so "Head of Early Career Recruiting" is a lead role and
# "Senior Staff Engineer" ranks as staff. Words that say little about level, such
# as "manager" and "associate", are left out on purpose.
PATTERNS = (
    (Seniority.LEAD, _words("head", "director", "vp", "vice president", "chief")),
    (Seniority.INTERN, _words("interns?", "internships?", "co-op")),
    (
        Seniority.ENTRY,
        _words("new grads?", "graduate", "junior", "jr", "entry[- ]level", "early career"),
    ),
    (
        Seniority.LEAD,
        # A staff accountant is a junior role, and lead generation is a sales task
        _words("staff(?! accountant)", "principal", "distinguished", "lead(?! gen)", "leader"),
    ),
    (Seniority.SENIOR, _words("senior", "sr")),
    (Seniority.MID, _words("mid[- ]level", "intermediate")),
)


def detect_seniority(title: str) -> Seniority:
    """Return the seniority a job title states, or UNKNOWN if it states none."""
    for seniority, pattern in PATTERNS:
        if pattern.search(title):
            return seniority
    return Seniority.UNKNOWN


def read_seniority(employment_type: str | None, title: str) -> Seniority:
    """Return INTERN if the job board labels the job that way, else check the title."""
    if (employment_type or "").lower() in {"intern", "internship"}:
        return Seniority.INTERN
    return detect_seniority(title)
