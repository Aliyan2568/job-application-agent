"""Tests for the Greenhouse client. No real requests are made."""

import pytest

from app.schemas.common import Seniority, WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.greenhouse import fetch_jobs, parse_job
from app.sources.http_client import SourceError
from tests.helpers import client_returning, load_fixture

BOARD = CompanyBoard(company="Acme", source="greenhouse", board="acme")


@pytest.fixture
def payload():
    return load_fixture("greenhouse_jobs.json")


def test_parse_full_posting(payload):
    job = parse_job(payload["jobs"][0], BOARD)
    assert job.key == "greenhouse:acme:1001"
    assert job.company == "Acme"
    assert job.title == "Backend Engineer"
    assert job.description == "About\nResearch & tools\n- Python"
    assert job.department == "Engineering"
    assert job.work_mode is WorkMode.REMOTE
    assert job.posted_at.isoformat() == "2026-12-01T09:00:00-05:00"


def test_parse_posting_with_missing_details(payload):
    job = parse_job(payload["jobs"][1], BOARD)
    assert job.location == ""
    assert job.department == ""
    assert job.description == ""
    assert job.posted_at is None


@pytest.mark.parametrize("location", [None, {"name": None}, {"name": "N/A"}, {"name": "na"}])
def test_parse_posting_without_a_real_location(payload, location):
    assert parse_job(payload["jobs"][0] | {"location": location}, BOARD).location == ""


def test_parse_reads_seniority_from_title(payload):
    posting = payload["jobs"][0] | {"title": "Senior Backend Engineer"}
    assert parse_job(posting, BOARD).seniority is Seniority.SENIOR


def test_fetch_requests_the_board_with_descriptions(payload):
    requests = []
    jobs = fetch_jobs(client_returning(payload, requests), BOARD)
    assert [job.external_id for job in jobs] == ["1001", "1002"]
    assert str(requests[0].url) == (
        "https://boards-api.greenhouse.io/v1/boards/acme/jobs?content=true"
    )


def test_fetch_empty_board():
    assert fetch_jobs(client_returning({"jobs": []}), BOARD) == []


@pytest.mark.parametrize("body", [[], {}, {"jobs": None}])
def test_fetch_rejects_unexpected_format(body):
    with pytest.raises(SourceError, match="unexpected response format"):
        fetch_jobs(client_returning(body), BOARD)


@pytest.mark.parametrize("broken", [{}, None, {"id": 1, "title": "", "absolute_url": "x"}])
def test_fetch_skips_malformed_posting(payload, caplog, broken):
    payload["jobs"].insert(0, broken)
    jobs = fetch_jobs(client_returning(payload), BOARD)
    assert len(jobs) == 2
    assert "Skipped a malformed posting on greenhouse/acme" in caplog.text
