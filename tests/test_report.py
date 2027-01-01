"""Tests for terminal output."""

from app.schemas.assessment import ScoredJob
from app.services.report import format_job, format_scored_job
from tests.factories import make_job
from tests.fakes import make_assessment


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


def test_format_scored_job_explains_the_score():
    scored = ScoredJob(
        job=make_job(),
        assessment=make_assessment(score=72, evidence=["Python", "SQL"], gaps=["Go", "AWS"]),
        unverified_matches=[{"requirement": "Kubernetes", "evidence": "Ran clusters"}],
    )
    lines = format_scored_job(scored).splitlines()
    assert lines[0] == "[72] Backend Engineer at Acme"
    assert lines[3:] == [
        "  Good fit.",
        "  Meets: Python; SQL",
        "  Gaps: Go; AWS",
        "  Not backed by your resume: Kubernetes",
    ]


def test_format_scored_job_leaves_out_empty_sections():
    scored = ScoredJob(
        job=make_job(), assessment=make_assessment(evidence=[]), unverified_matches=[]
    )
    assert format_scored_job(scored).splitlines()[3:] == ["  Good fit."]
