"""Tests for the Lever client. No real requests are made."""

import pytest

from app.schemas.common import Seniority, WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.http_client import SourceError
from app.sources.lever import fetch_jobs, parse_job
from tests.helpers import client_returning, load_fixture

BOARD = CompanyBoard(company="Acme", source="lever", board="acme")


@pytest.fixture
def payload():
    return load_fixture("lever_postings.json")


def test_parse_full_posting(payload):
    job = parse_job(payload[0], BOARD)
    assert job.key == "lever:acme:aaaa-1111"
    assert job.title == "Backend Engineer"
    assert job.location == "New York, NY; Denver, CO"
    assert job.department == "Platform"
    assert job.work_mode is WorkMode.HYBRID
    assert job.posted_at.isoformat() == "2025-12-01T09:00:00+00:00"


def test_description_includes_every_section(payload):
    assert parse_job(payload[0], BOARD).description == (
        "About Acme\nWhat We Require\n- Python\n- SQL\nBenefits"
    )


def test_parse_posting_with_missing_details(payload):
    job = parse_job(payload[1], BOARD)
    assert job.location == "Remote - US"
    assert job.work_mode is WorkMode.REMOTE
    assert job.description == ""
    assert job.posted_at is None


def test_parse_reads_internship_from_commitment(payload):
    payload[0]["categories"]["commitment"] = "Internship"
    assert parse_job(payload[0], BOARD).seniority is Seniority.INTERN


def test_fetch_requests_the_board_as_json(payload):
    requests = []
    jobs = fetch_jobs(client_returning(payload, requests), BOARD)
    assert [job.external_id for job in jobs] == ["aaaa-1111", "bbbb-2222"]
    assert str(requests[0].url) == "https://api.lever.co/v0/postings/acme?mode=json"


def test_fetch_empty_board():
    assert fetch_jobs(client_returning([]), BOARD) == []


def test_fetch_rejects_unexpected_format():
    with pytest.raises(SourceError, match="unexpected response format"):
        fetch_jobs(client_returning({"ok": True}), BOARD)


def test_fetch_skips_malformed_posting(payload):
    assert len(fetch_jobs(client_returning([{}, *payload]), BOARD)) == 2
