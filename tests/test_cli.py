"""Tests for the command line. No real requests are made."""

import httpx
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


def test_one_failed_board_does_not_hide_the_others(preferences_file, monkeypatch, capsys):
    def handler(request):
        if request.url.path.endswith("/gone"):
            return httpx.Response(404)
        return httpx.Response(200, json=load_fixture("lever_postings.json"))

    use_client(monkeypatch, httpx.Client(transport=httpx.MockTransport(handler)))
    assert cli.main(["jobs"]) == 0
    output = capsys.readouterr()
    assert "Backend Engineer at Acme" in output.out
    assert "check the board name" in output.err


def test_exit_code_shows_when_every_board_failed(preferences_file, monkeypatch):
    missing = httpx.MockTransport(lambda request: httpx.Response(404))
    use_client(monkeypatch, httpx.Client(transport=missing))
    assert cli.main(["jobs"]) == 1


def test_invalid_preferences_are_explained(preferences_file, capsys):
    preferences_file.write_text("{}")
    assert cli.main(["jobs"]) == 1
    assert "companies: Field required" in capsys.readouterr().err
