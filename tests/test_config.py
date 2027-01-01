"""Tests for application settings."""

import pytest

from app.config import PROJECT_ROOT, Settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    monkeypatch.delenv("RESUME_PATH", raising=False)
    monkeypatch.delenv("PREFERENCES_PATH", raising=False)
    monkeypatch.delenv("DATABASE_PATH", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)


def test_defaults_point_to_sample_files():
    settings = Settings(_env_file=None)
    assert settings.resume_path == PROJECT_ROOT / "data/sample_resume.json"
    assert settings.preferences_path == PROJECT_ROOT / "data/sample_preferences.json"
    assert settings.database_path == PROJECT_ROOT / "data/scores.db"


def test_relative_path_starts_from_project_root(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("RESUME_PATH", "data/resume.json")
    assert Settings(_env_file=None).resume_path == PROJECT_ROOT / "data/resume.json"


def test_absolute_path_is_kept(monkeypatch, tmp_path):
    monkeypatch.setenv("RESUME_PATH", str(tmp_path / "resume.json"))
    assert Settings(_env_file=None).resume_path == tmp_path / "resume.json"


def test_api_key_is_hidden_when_settings_are_printed(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "secret-value")
    settings = Settings(_env_file=None)
    assert settings.groq_api_key.get_secret_value() == "secret-value"
    assert "secret-value" not in repr(settings)


def test_api_key_is_optional():
    assert Settings(_env_file=None).groq_api_key.get_secret_value() == ""
