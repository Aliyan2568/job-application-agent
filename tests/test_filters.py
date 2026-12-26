"""Tests for the job filters."""

import pytest

from app.schemas.job import Job
from app.schemas.preferences import SearchPreferences
from app.services.filters import matches_seniority, matches_title


def make_job(**overrides) -> Job:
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
    board = {"company": "Acme", "source": "lever", "board": "acme"}
    return SearchPreferences(companies=[board], **filters)


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Backend Engineer", True),
        ("Data Engineer", True),
        ("Account Executive", False),
        ("Backend Engineering Manager", False),  # excluded words win
    ],
)
def test_matches_title(title, expected):
    preferences = make_preferences(
        title_keywords=["backend", "data engineer"], excluded_title_keywords=["manager"]
    )
    assert matches_title(make_job(title=title), preferences) is expected


def test_no_title_keywords_allows_every_title():
    assert matches_title(make_job(), make_preferences())


def test_exclusions_apply_without_wanted_keywords():
    assert not matches_title(make_job(), make_preferences(excluded_title_keywords=["backend"]))


@pytest.mark.parametrize(
    ("seniority", "expected"),
    [("intern", True), ("entry", True), ("senior", False), ("unknown", True)],
)
def test_matches_seniority(seniority, expected):
    preferences = make_preferences(seniority_levels=["intern", "entry"])
    assert matches_seniority(make_job(seniority=seniority), preferences) is expected


def test_no_seniority_levels_allows_every_level():
    assert matches_seniority(make_job(seniority="senior"), make_preferences())
