"""Tests for the job filters."""

import pytest

from app.services.filters import filter_jobs, matches_location, matches_seniority, matches_title
from tests.factories import make_job, make_preferences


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


@pytest.mark.parametrize(
    ("location", "expected"),
    [
        ("New York, NY (HQ)", True),
        ("San Francisco, CA • New York, NY", True),
        ("US-NYC", True),
        ("London, England", False),
        ("Remote (US)", True),
        ("US-Remote", True),
        ("Remote - India", False),
        ("Chicago, Remote", True),  # remote with no region named
        ("Remote - New York", True),  # wanted locations count as remote regions
        ("", True),
    ],
)
def test_matches_location(location, expected):
    preferences = make_preferences(
        locations=["New York, NY", "New York", "NYC"], remote_regions=["US"]
    )
    assert matches_location(make_job(location=location), preferences) is expected


def test_no_location_filters_allows_every_place():
    assert matches_location(make_job(location="London"), make_preferences())
    assert matches_location(make_job(location="Remote - India"), make_preferences())


@pytest.mark.parametrize(
    ("location", "work_mode", "expected"),
    [
        ("Remote - New York", "remote", False),
        ("New York", "remote", False),  # labeled remote by the job board
        ("", "remote", False),
        ("New York, US-Remote", "remote", True),  # also has an office
        ("New York", "hybrid", True),
    ],
)
def test_remote_jobs_can_be_turned_off(location, work_mode, expected):
    preferences = make_preferences(locations=["New York"], include_remote=False)
    job = make_job(location=location, work_mode=work_mode)
    assert matches_location(job, preferences) is expected


def test_board_label_makes_a_plain_location_remote():
    preferences = make_preferences(locations=["New York"], remote_regions=["United States"])
    job = make_job(location="United States", work_mode="remote")
    assert matches_location(job, preferences)
    assert not matches_location(job.model_copy(update={"work_mode": "onsite"}), preferences)


def test_filter_jobs_applies_every_check():
    wanted = make_job(external_id="1", location="New York", description="Build APIs")
    jobs = [
        make_job(external_id="2", location="London", description="Build APIs"),
        wanted,
        wanted,
        make_job(external_id="3", location="New York", title="Recruiter"),
        make_job(external_id="4", location="New York", seniority="senior"),
    ]
    preferences = make_preferences(
        title_keywords=["engineer"], locations=["New York"], seniority_levels=["entry"]
    )
    assert filter_jobs(jobs, preferences) == [wanted]
