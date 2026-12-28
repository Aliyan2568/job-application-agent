"""Builders for test data."""

from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences


def make_job(**overrides) -> Job:
    """Return a valid job, with any fields replaced."""
    fields = {
        "source": "lever",
        "board": "acme",
        "external_id": "1",
        "company": "Acme",
        "title": "Backend Engineer",
        "url": "https://example.com/jobs/1",
    }
    return Job(**(fields | overrides))


def make_preferences(**filters) -> SearchPreferences:
    """Return preferences for one company with the given filters."""
    board = {"company": "Acme", "source": "lever", "board": "acme"}
    return SearchPreferences(companies=[board], **filters)
