"""Tests for saved scores."""

import sqlite3

import pytest

from app.schemas.assessment import ScoredJob
from app.schemas.resume import Resume
from app.services.score_store import ScoreStore, score_fingerprint
from tests.factories import make_job
from tests.fakes import make_assessment

RESUME = Resume(name="Sam Sample", skills=["Python"])


def test_fingerprint_is_stable():
    first = score_fingerprint(make_job(), RESUME, "model")
    assert first == score_fingerprint(make_job(), RESUME, "model")


@pytest.mark.parametrize(
    ("job", "resume", "model"),
    [
        (make_job(description="Updated"), RESUME, "model"),
        (make_job(external_id="2"), RESUME, "model"),
        (make_job(), Resume(name="Sam Sample", skills=["Python", "SQL"]), "model"),
        (make_job(), RESUME, "other-model"),
    ],
)
def test_fingerprint_changes_with_anything_that_affects_the_score(job, resume, model):
    original = score_fingerprint(make_job(), RESUME, "model")
    assert score_fingerprint(job, resume, model) != original


def make_scored(score=80) -> ScoredJob:
    assessment = make_assessment(score=score)
    return ScoredJob(job=make_job(), assessment=assessment, unverified_matches=[])


def test_scores_are_kept_between_runs(tmp_path):
    path = tmp_path / "new folder" / "scores.db"
    with ScoreStore(path) as store:
        store.save("a", make_scored())
    with ScoreStore(path) as store:
        assert store.get("a") == make_scored()
        assert store.get("b") is None


def test_saving_again_replaces_the_score(tmp_path):
    with ScoreStore(tmp_path / "scores.db") as store:
        store.save("a", make_scored(score=10))
        store.save("a", make_scored(score=90))
        assert store.get("a").assessment.score == 90


def test_score_in_an_old_format_is_ignored(tmp_path):
    path = tmp_path / "scores.db"
    with ScoreStore(path) as store:
        store.save("a", make_scored())
    connection = sqlite3.connect(path)
    with connection:
        connection.execute("UPDATE scores SET scored_job = '{}'")
    connection.close()
    with ScoreStore(path) as store:
        assert store.get("a") is None


def test_file_that_is_not_a_database_is_an_error(tmp_path):
    path = tmp_path / "scores.db"
    path.write_text("this is not a database file" * 50)
    with pytest.raises(sqlite3.Error):
        ScoreStore(path)
