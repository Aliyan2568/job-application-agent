"""Checks that the committed sample preferences stay valid."""

from app.config import PROJECT_ROOT
from app.schemas.common import JobSource
from app.services.loaders import load_preferences


def test_sample_preferences_cover_every_source():
    preferences = load_preferences(PROJECT_ROOT / "data/sample_preferences.json")
    assert {entry.source for entry in preferences.companies} == set(JobSource)
