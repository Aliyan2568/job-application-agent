"""Tests for the Greenhouse client. No real requests are made."""

import json
from pathlib import Path

import httpx
import pytest

from app.schemas.common import WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.greenhouse import fetch_jobs, parse_job
from app.sources.http_client import SourceError

BOARD = CompanyBoard(company="Acme", source="greenhouse", board="acme")
FIXTURE = Path(__file__).parent / "fixtures" / "greenhouse_jobs.json"


@pytest.fixture
def payload():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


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


def test_parse_posting_with_null_location(payload):
    assert parse_job(payload["jobs"][0] | {"location": None}, BOARD).location == ""


def client_returning(body):
    return httpx.Client(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body))
    )


def test_fetch_requests_the_board_with_descriptions(payload):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json=payload)

    jobs = fetch_jobs(httpx.Client(transport=httpx.MockTransport(handler)), BOARD)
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
    assert "Skipped a malformed posting on acme" in caplog.text
