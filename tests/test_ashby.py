"""Tests for the Ashby client. No real requests are made."""

import pytest

from app.schemas.common import WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.ashby import parse_job
from tests.helpers import load_fixture

BOARD = CompanyBoard(company="Acme", source="ashby", board="acme")


@pytest.fixture
def payload():
    return load_fixture("ashby_jobs.json")


def test_parse_full_posting(payload):
    job = parse_job(payload["jobs"][0], BOARD)
    assert job.key == "ashby:acme:cccc-3333"
    assert job.title == "Backend Engineer"
    assert job.location == "New York, NY; Remote (Canada)"
    assert job.department == "Engineering"
    assert job.description == "About\n- Python"
    assert job.posted_at.isoformat() == "2026-12-01T09:00:00+00:00"


def test_hybrid_job_flagged_as_remote_stays_hybrid(payload):
    assert payload["jobs"][0]["isRemote"] is True
    assert parse_job(payload["jobs"][0], BOARD).work_mode is WorkMode.HYBRID


def test_parse_posting_with_missing_details(payload):
    job = parse_job(payload["jobs"][1], BOARD)
    assert job.location == "Denver, CO"
    assert job.work_mode is WorkMode.UNKNOWN
    assert job.department == ""
    assert job.posted_at is None
