"""Tests for the command line. No real requests are made."""

import pytest

from app import cli
from app.config import Settings
from tests.helpers import client_returning, load_fixture

PREFERENCES = """{"companies": [
    {"company": "Acme", "source": "lever", "board": "acme"},
    {"company": "Gone", "source": "lever", "board": "gone"}
]}"""


@pytest.fixture
def preferences_file(tmp_path, monkeypatch):
    path = tmp_path / "preferences.json"
    path.write_text(PREFERENCES)
    settings = Settings(_env_file=None, preferences_path=path)
    monkeypatch.setattr(cli, "get_settings", lambda: settings)
    return path


def use_client(monkeypatch, client):
    monkeypatch.setattr(cli, "create_client", lambda: client)


def test_jobs_lists_matches(preferences_file, monkeypatch, capsys):
    use_client(monkeypatch, client_returning(load_fixture("lever_postings.json")))
    assert cli.main(["jobs"]) == 0
    output = capsys.readouterr()
    assert "Backend Engineer at Acme" in output.out
    assert "Data Analyst at Acme" in output.out
    assert "4 of 4 open jobs match." in output.err


def test_a_command_is_required(capsys):
    with pytest.raises(SystemExit):
        cli.main([])
    assert "command" in capsys.readouterr().err


def test_limit_shortens_the_list_but_not_the_count(preferences_file, monkeypatch, capsys):
    use_client(monkeypatch, client_returning(load_fixture("lever_postings.json")))
    assert cli.main(["jobs", "--limit", "1"]) == 0
    output = capsys.readouterr()
    assert output.out.count("https://") == 1
    assert "4 of 4 open jobs match." in output.err


@pytest.mark.parametrize("limit", ["0", "-1", "many"])
def test_invalid_limit_is_rejected(limit):
    with pytest.raises(SystemExit):
        cli.main(["jobs", "--limit", limit])
