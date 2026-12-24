"""Tests for loading input files."""

import pytest

from app.services.loaders import DataFileError, load_preferences, load_resume

VALID_RESUME = '{"name": "Zoë", "skills": ["Python"]}'


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_load_resume(tmp_path, encoding):
    path = tmp_path / "resume.json"
    path.write_text(VALID_RESUME, encoding=encoding)
    assert load_resume(path).name == "Zoë"


def test_load_preferences(tmp_path):
    path = tmp_path / "preferences.json"
    path.write_text('{"companies": [{"company": "Acme", "source": "lever", "board": "acme"}]}')
    assert load_preferences(path).companies[0].board == "acme"


def test_missing_file(tmp_path):
    with pytest.raises(DataFileError, match="Could not read"):
        load_resume(tmp_path / "missing.json")


def test_file_that_is_not_utf8(tmp_path):
    path = tmp_path / "resume.json"
    path.write_bytes(VALID_RESUME.encode("utf-16"))
    with pytest.raises(DataFileError, match="Could not read"):
        load_resume(path)


def test_broken_json(tmp_path):
    path = tmp_path / "resume.json"
    path.write_text("{")
    with pytest.raises(DataFileError, match="Invalid JSON"):
        load_resume(path)


def test_error_names_the_field_but_not_its_contents(tmp_path):
    path = tmp_path / "resume.json"
    path.write_text('{"name": "Sam", "skills": "private text"}')
    with pytest.raises(DataFileError) as caught:
        load_resume(path)
    assert "skills" in str(caught.value)
    assert "private text" not in str(caught.value)
