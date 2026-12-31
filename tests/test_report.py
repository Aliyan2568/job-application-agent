"""Tests for terminal output."""

from app.services.report import format_job
from tests.factories import make_job


def test_format_job_with_every_detail():
    job = make_job(
        location="New York, NY",
        work_mode="hybrid",
        seniority="entry",
        posted_at="2026-12-01T09:00:00Z",
    )
    assert format_job(job).splitlines() == [
        "Backend Engineer at Acme",
        "  New York, NY | hybrid | entry | posted 2026-12-01",
        "  https://example.com/jobs/1",
    ]


def test_format_job_leaves_out_unknown_details():
    assert format_job(make_job()).splitlines()[1] == "  Location not stated"


def test_format_job_removes_control_characters():
    text = format_job(make_job(title="Engineer\x1b[31m\nFake line", location="São Paulo"))
    assert text.splitlines()[0] == "Engineer[31mFake line at Acme"
    assert "São Paulo" in text
