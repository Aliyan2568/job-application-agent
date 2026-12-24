"""Tests for the Greenhouse client. No real requests are made."""

import json
from pathlib import Path

import pytest

from app.schemas.common import WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.greenhouse import parse_job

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
