"""Tests for writing a resume as text."""

from app.schemas.resume import Resume
from app.services.resume_text import resume_to_text


def test_full_resume():
    resume = Resume(
        name="Sam Sample",
        summary="Python developer.",
        skills=["Python", "SQL"],
        experience=[
            {
                "title": "Intern",
                "company": "Acme",
                "start_date": "2026-05-18",
                "end_date": "2026-08-14",
                "bullets": ["Built an API"],
            },
            {"title": "Tutor", "company": "State", "start_date": "2026-09-01"},
        ],
        projects=[{"name": "Pipeline", "technologies": ["Python"], "bullets": ["Loaded data"]}],
        education=[{"school": "State", "degree": "BS", "graduation_year": 2027}],
    )
    assert resume_to_text(resume).splitlines() == [
        "Summary: Python developer.",
        "Skills: Python, SQL",
        "Experience: Intern at Acme (2026-05 to 2026-08)",
        "- Built an API",
        "Experience: Tutor at State (2026-09 to present)",
        "Project: Pipeline (Python)",
        "- Loaded data",
        "Education: BS, State (2027)",
    ]


def test_minimal_resume_leaves_out_the_name():
    assert resume_to_text(Resume(name="Sam Sample", skills=["Python"])) == "Skills: Python"
