"""Checks that decide whether a job is worth scoring."""

from collections.abc import Iterable

from app.schemas.common import Seniority, WorkMode
from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences
from app.services.duplicates import remove_duplicates
from app.services.keywords import contains_keyword
from app.services.locations import is_open_remote, split_location


def filter_jobs(jobs: Iterable[Job], preferences: SearchPreferences) -> list[Job]:
    """Return the jobs worth scoring, without duplicates."""
    matching = (
        job
        for job in jobs
        if matches_title(job, preferences)
        and matches_seniority(job, preferences)
        and matches_location(job, preferences)
    )
    # Remove duplicates last, so the copy that is kept is in a wanted location
    return remove_duplicates(matching)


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


def matches_location(job: Job, preferences: SearchPreferences) -> bool:
    """Return True if the job has a wanted office or allowed remote work.

    Jobs that name no place are kept, unless they are remote and remote is off.
    """
    office, remote = split_location(job.location)
    if job.work_mode is WorkMode.REMOTE and not remote:
        # Only the job board's label says remote, so the places are remote regions
        office, remote = [], office or ["Remote"]
    if not office and not remote:
        return True
    return _matches_office(office, preferences) or _matches_remote(remote, preferences)


def _matches_office(places: list[str], preferences: SearchPreferences) -> bool:
    if not places:
        return False
    return not preferences.locations or _names_any(places, preferences.locations)


def _matches_remote(places: list[str], preferences: SearchPreferences) -> bool:
    if not places or not preferences.include_remote:
        return False
    if not preferences.remote_regions or any(map(is_open_remote, places)):
        return True
    return _names_any(places, preferences.remote_regions + preferences.locations)


def _names_any(places: list[str], wanted: list[str]) -> bool:
    # Rejoin the parts so that "New York, NY" can match as one phrase
    text = ", ".join(places)
    return any(contains_keyword(text, name) for name in wanted)
