"""Tests for the command line. No real requests are made."""

import httpx
import pytest

from app import cli
from app.config import Settings
from tests.fakes import FakeLLM, make_assessment
from tests.helpers import client_returning, load_fixture

PREFERENCES = """{"companies": [
    {"company": "Acme", "source": "lever", "board": "acme"},
    {"company": "Gone", "source": "lever", "board": "gone"}
]}"""


@pytest.fixture
def preferences_file(tmp_path, monkeypatch):
    path = tmp_path / "preferences.json"
    path.write_text(PREFERENCES)
    settings = Settings(
        _env_file=None,
        preferences_path=path,
        database_path=tmp_path / "scores.db",
        groq_api_key="",
    )
    monkeypatch.setattr(cli, "get_settings", lambda: settings)
    return path


def use_client(monkeypatch, client):
    monkeypatch.setattr(cli, "create_client", lambda: client)


def use_postings(monkeypatch):
    """Serve two postings from one board, with the other board missing."""

    def handler(request):
        if request.url.path.endswith("/gone"):
            return httpx.Response(404)
        return httpx.Response(200, json=load_fixture("lever_postings.json"))

    def create_client():
        return httpx.Client(transport=httpx.MockTransport(handler))

    monkeypatch.setattr(cli, "create_client", create_client)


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
    use_postings(monkeypatch)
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


def test_rank_prints_the_best_job_first(preferences_file, monkeypatch, capsys):
    use_postings(monkeypatch)
    llm = FakeLLM(make_assessment(score=40), make_assessment(score=90))
    monkeypatch.setattr(cli, "create_llm", lambda settings: llm)
    assert cli.main(["rank"]) == 0
    output = capsys.readouterr()
    assert output.out.index("[90] Data Analyst") < output.out.index("[40] Backend Engineer")
    assert "Scored Backend Engineer at Acme" in output.err


def test_rank_without_a_key_explains_what_to_do(preferences_file, monkeypatch, capsys):
    use_postings(monkeypatch)
    assert cli.main(["rank"]) == 1
    errors = capsys.readouterr().err
    assert "GROQ_API_KEY is not set" in errors
    assert "not scored yet: 2" in errors


def test_rank_explains_a_damaged_database(preferences_file, monkeypatch, capsys):
    use_postings(monkeypatch)
    (preferences_file.parent / "scores.db").write_text("not a database" * 100)
    assert cli.main(["rank"]) == 1
    assert "Could not use the score database" in capsys.readouterr().err


def test_rank_scores_new_jobs_in_batches(preferences_file, monkeypatch, capsys):
    use_postings(monkeypatch)
    llm = FakeLLM(make_assessment(score=40), make_assessment(score=90))
    monkeypatch.setattr(cli, "create_llm", lambda settings: llm)
    assert cli.main(["rank", "--max-new", "1"]) == 0
    assert "not scored yet: 1" in capsys.readouterr().err
    assert cli.main(["rank", "--max-new", "1", "--limit", "1"]) == 0
    assert "[90] Data Analyst" in capsys.readouterr().out
    assert len(llm.prompts) == 2


def test_rank_can_show_saved_scores_only(preferences_file, monkeypatch, capsys):
    use_postings(monkeypatch)
    assert cli.main(["rank", "--max-new", "0"]) == 0
    assert "GROQ_API_KEY" not in capsys.readouterr().err


def test_negative_max_new_is_rejected():
    with pytest.raises(SystemExit):
        cli.main(["rank", "--max-new", "-1"])
