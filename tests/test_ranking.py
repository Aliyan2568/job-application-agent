"""Tests for ranking jobs with saved scores. No real requests are made."""

import pytest

from app.schemas.resume import Resume
from app.services.llm import LLMUnavailableError
from app.services.ranking import rank_jobs
from app.services.score_store import ScoreStore
from tests.factories import make_job
from tests.fakes import FakeLLM, make_assessment

RESUME = Resume(name="Sam Sample", skills=["Python"])
JOBS = [make_job(external_id=str(number)) for number in range(1, 4)]


@pytest.fixture
def store(tmp_path):
    with ScoreStore(tmp_path / "scores.db") as store:
        yield store


def rank(store, llm, jobs=JOBS, max_new=10, **options):
    return rank_jobs(jobs, RESUME, "model", store, lambda: llm, max_new, **options)


def ids(result):
    return [scored.job.external_id for scored in result.scored]


def no_llm():
    raise LLMUnavailableError("no key")


def test_saved_scores_are_not_requested_again(store):
    rank(store, FakeLLM(make_assessment(50), make_assessment(70)), jobs=JOBS[:2])
    llm = FakeLLM(make_assessment(60))
    result = rank(store, llm)
    assert ids(result) == ["2", "3", "1"]
    assert len(llm.prompts) == 1


def test_max_new_limits_requests(store):
    llm = FakeLLM(make_assessment())
    result = rank(store, llm, max_new=1)
    assert ids(result) == ["1"]
    assert result.unscored == JOBS[1:]
    assert result.stop_reason is None


def test_saved_scores_work_without_a_language_model(store):
    rank(store, FakeLLM(make_assessment()), jobs=JOBS[:1])
    result = rank_jobs(JOBS[:1], RESUME, "model", store, no_llm, max_new=10)
    assert ids(result) == ["1"]
    assert result.stop_reason is None


def test_missing_language_model_still_shows_saved_scores(store):
    rank(store, FakeLLM(make_assessment()), jobs=JOBS[:1])
    result = rank_jobs(JOBS, RESUME, "model", store, no_llm, max_new=10)
    assert ids(result) == ["1"]
    assert result.unscored == JOBS[1:]
    assert result.stop_reason == "no key"


def test_scores_are_saved_before_an_interruption(store):
    with pytest.raises(KeyboardInterrupt):
        rank(store, FakeLLM(make_assessment(), KeyboardInterrupt()))
    assert ids(rank(store, FakeLLM(), max_new=0)) == ["1"]


def test_saved_score_uses_current_job_details(store):
    rank(store, FakeLLM(make_assessment()), jobs=JOBS[:1])
    moved = JOBS[0].model_copy(update={"department": "Platform"})
    result = rank(store, FakeLLM(), jobs=[moved])
    assert result.scored[0].job.department == "Platform"
