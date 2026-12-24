"""Checks that the committed sample resume stays valid."""

from app.config import PROJECT_ROOT
from app.services.loaders import load_resume


def test_sample_resume_loads():
    resume = load_resume(PROJECT_ROOT / "data/sample_resume.json")
    assert resume.experience
    assert resume.projects
