"""Tests for application settings."""

import pytest

from app.config import PROJECT_ROOT, Settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    monkeypatch.delenv("RESUME_PATH", raising=False)
    monkeypatch.delenv("PREFERENCES_PATH", raising=False)


def test_defaults_point_to_sample_files():
    settings = Settings(_env_file=None)
    assert settings.resume_path == PROJECT_ROOT / "data/sample_resume.json"
    assert settings.preferences_path == PROJECT_ROOT / "data/sample_preferences.json"


def test_relative_path_starts_from_project_root(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("RESUME_PATH", "data/resume.json")
    assert Settings(_env_file=None).resume_path == PROJECT_ROOT / "data/resume.json"


def test_absolute_path_is_kept(monkeypatch, tmp_path):
    monkeypatch.setenv("RESUME_PATH", str(tmp_path / "resume.json"))
    assert Settings(_env_file=None).resume_path == tmp_path / "resume.json"
