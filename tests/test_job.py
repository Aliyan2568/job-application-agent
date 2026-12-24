"""Tests for the job posting model."""

import pytest
from pydantic import ValidationError

from app.schemas.common import Seniority, WorkMode
from app.schemas.job import Job


def make_job(**overrides) -> Job:
    fields = {
        "source": "greenhouse",
        "board": "acme",
        "external_id": "123",
        "company": "Acme",
        "title": "Backend Engineer",
        "url": "https://example.com/jobs/123",
    }
    return Job(**(fields | overrides))


def test_optional_fields_have_safe_defaults():
    job = make_job()
    assert job.work_mode is WorkMode.UNKNOWN
    assert job.seniority is Seniority.UNKNOWN
    assert job.posted_at is None


def test_key_identifies_a_posting():
    assert make_job().key == "greenhouse:acme:123"
    assert make_job(source="lever").key != make_job().key


@pytest.mark.parametrize(
    "overrides",
    [
        {"source": "linkedin"},
        {"url": "not a url"},
        {"title": " "},
        {"posted_at": "2026-12-01T09:00:00"},  # no timezone
    ],
)
def test_invalid_values_are_rejected(overrides):
    with pytest.raises(ValidationError):
        make_job(**overrides)


def test_job_survives_json_round_trip():
    job = make_job(posted_at="2026-12-01T09:00:00Z")
    assert Job.model_validate_json(job.model_dump_json()) == job
