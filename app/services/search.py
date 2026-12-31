"""Find jobs that match the search preferences."""

from dataclasses import dataclass
from datetime import UTC, datetime

import httpx

from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences
from app.services.filters import filter_jobs
from app.sources.boards import fetch_boards

OLDEST = datetime.min.replace(tzinfo=UTC)


@dataclass
class SearchResult:
    """Matching jobs, how many postings were checked, and boards that failed."""

    jobs: list[Job]
    checked: int
    errors: dict[str, str]


def find_jobs(client: httpx.Client, preferences: SearchPreferences) -> SearchResult:
    """Fetch every board and return the matching jobs, newest first."""
    fetched = fetch_boards(client, preferences.companies)
    jobs = filter_jobs(fetched.jobs, preferences)
    # Jobs without a date go last
    jobs.sort(key=lambda job: job.posted_at or OLDEST, reverse=True)
    return SearchResult(jobs=jobs, checked=len(fetched.jobs), errors=fetched.errors)
