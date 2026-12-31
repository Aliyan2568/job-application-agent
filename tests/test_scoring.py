"""Tests for job scoring. No real requests are made."""

from app.services.scoring import (
    MAX_DESCRIPTION_CHARS,
    build_job_prompt,
    build_system_prompt,
)
from tests.factories import make_job


def test_system_prompt_contains_the_resume():
    assert "<resume>\nSkills: Python\n</resume>" in build_system_prompt("Skills: Python")


def test_job_prompt_contains_the_posting():
    prompt = build_job_prompt(make_job(location="New York", description="Build APIs"))
    assert "Title: Backend Engineer" in prompt
    assert "Location: New York" in prompt
    assert "Build APIs" in prompt


def test_job_prompt_shortens_very_long_descriptions():
    prompt = build_job_prompt(make_job(description="x" * (MAX_DESCRIPTION_CHARS + 500)))
    assert prompt.count("x") == MAX_DESCRIPTION_CHARS
