"""Checks that decide whether a job is worth scoring."""

from app.schemas.common import Seniority
from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences
from app.services.keywords import contains_keyword


def matches_title(job: Job, preferences: SearchPreferences) -> bool:
    """Return True if the title has a wanted keyword and no excluded one."""
    if any(contains_keyword(job.title, word) for word in preferences.excluded_title_keywords):
        return False
    wanted = preferences.title_keywords
    return not wanted or any(contains_keyword(job.title, word) for word in wanted)


def matches_seniority(job: Job, preferences: SearchPreferences) -> bool:
    """Return True if the level is wanted or unknown.

    Many titles do not state a level, so unknown jobs are kept for scoring.
    """
    wanted = preferences.seniority_levels
    return not wanted or job.seniority is Seniority.UNKNOWN or job.seniority in wanted
