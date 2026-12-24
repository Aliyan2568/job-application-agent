"""Tests for the resume models."""

import pytest
from pydantic import ValidationError

from app.schemas.resume import Education, Experience, Resume


def test_minimal_resume_is_valid():
    resume = Resume(name="Sam", skills=["Python"])
    assert resume.experience == []
    assert resume.projects == []


def test_resume_needs_at_least_one_skill():
    with pytest.raises(ValidationError):
        Resume(name="Sam", skills=[])


def test_missing_end_date_means_current_job():
    job = Experience(title="Developer", company="Acme", start_date="2025-01-01")
    assert job.end_date is None


def test_job_cannot_end_before_it_starts():
    with pytest.raises(ValidationError, match="end_date is before start_date"):
        Experience(
            title="Developer", company="Acme", start_date="2025-01-01", end_date="2024-01-01"
        )


def test_unlikely_graduation_year_is_rejected():
    with pytest.raises(ValidationError):
        Education(school="State University", degree="BS", graduation_year=27)
