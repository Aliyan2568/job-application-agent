"""Tests for the Ashby client. No real requests are made."""

import pytest

from app.schemas.common import Seniority, WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.ashby import fetch_jobs, parse_job
from app.sources.http_client import SourceError
from tests.helpers import client_returning, load_fixture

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


def test_parse_reads_internship_from_employment_type(payload):
    posting = payload["jobs"][0] | {"employmentType": "Intern"}
    assert parse_job(posting, BOARD).seniority is Seniority.INTERN


def test_fetch_requests_the_board(payload):
    requests = []
    jobs = fetch_jobs(client_returning(payload, requests), BOARD)
    assert [job.external_id for job in jobs] == ["cccc-3333", "dddd-4444"]
    assert str(requests[0].url) == "https://api.ashbyhq.com/posting-api/job-board/acme"


@pytest.mark.parametrize("body", [[], {}, {"jobs": None}])
def test_fetch_rejects_unexpected_format(body):
    with pytest.raises(SourceError, match="unexpected response format"):
        fetch_jobs(client_returning(body), BOARD)


def test_fetch_skips_malformed_posting(payload):
    payload["jobs"] += [{}, None]
    assert len(fetch_jobs(client_returning(payload), BOARD)) == 2


def test_fetch_leaves_out_unlisted_postings(payload):
    payload["jobs"][0]["isListed"] = False
    jobs = fetch_jobs(client_returning(payload), BOARD)
    assert [job.external_id for job in jobs] == ["dddd-4444"]
