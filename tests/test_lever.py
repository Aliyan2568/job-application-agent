"""Tests for the Lever client. No real requests are made."""

import pytest

from app.schemas.common import WorkMode
from app.schemas.preferences import CompanyBoard
from app.sources.lever import parse_job
from tests.helpers import load_fixture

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
