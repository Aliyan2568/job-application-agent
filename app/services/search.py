"""Find jobs that match the search preferences."""

from dataclasses import dataclass

import httpx

from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences
from app.services.filters import filter_jobs
from app.sources.boards import fetch_boards


@dataclass
class SearchResult:
    """Matching jobs, how many postings were checked, and boards that failed."""

    jobs: list[Job]
    checked: int
    errors: dict[str, str]


def find_jobs(client: httpx.Client, preferences: SearchPreferences) -> SearchResult:
    """Fetch every board and return the matching jobs."""
    fetched = fetch_boards(client, preferences.companies)
    jobs = filter_jobs(fetched.jobs, preferences)
    return SearchResult(jobs=jobs, checked=len(fetched.jobs), errors=fetched.errors)
