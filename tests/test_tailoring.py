"""Tests for tailoring a resume. No real requests are made."""

import pytest

from app.schemas.resume import Resume
from app.services.tailoring import (
    build_tailoring_prompt,
    list_bullets,
    order_by_relevance,
)

RESUME = Resume(
    name="Sam Sample",
    skills=["Git", "Python", "SQL"],
    experience=[
        {
            "title": "Intern",
            "company": "Acme",
            "start_date": "2026-05-01",
            "bullets": ["Helped build an API", "Wrote tests"],
        }
    ],
    projects=[{"name": "Pipeline", "technologies": ["Python"], "bullets": ["Loaded data"]}],
)


def test_bullets_are_numbered_across_sections():
    assert list_bullets(RESUME) == [
        (1, "Intern at Acme", "Helped build an API"),
        (2, "Intern at Acme", "Wrote tests"),
        (3, "Pipeline (Python)", "Loaded data"),
    ]


def test_prompt_has_bullets_and_skills_but_no_name():
    prompt = build_tailoring_prompt(RESUME, list_bullets(RESUME))
    assert "2. [Intern at Acme] Wrote tests" in prompt
    assert "<skills>\nGit\nPython\nSQL\n</skills>" in prompt
    assert "Sam Sample" not in prompt


@pytest.mark.parametrize(
    ("preferred", "expected"),
    [
        (["SQL", "Python", "Git"], ["SQL", "Python", "Git"]),
        (["Python"], ["Python", "Git", "SQL"]),  # nothing is lost
        (["Kubernetes", "SQL", "SQL"], ["SQL", "Git", "Python"]),  # nothing is added
    ],
)
def test_order_by_relevance(preferred, expected):
    assert order_by_relevance(RESUME.skills, preferred) == expected
