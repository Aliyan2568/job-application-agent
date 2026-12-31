"""Tests for job scoring. No real requests are made."""

from app.schemas.assessment import FitAssessment
from app.schemas.resume import Resume
from app.services.llm import LLMError, LLMUnavailableError
from app.services.scoring import (
    MAX_DESCRIPTION_CHARS,
    build_job_prompt,
    build_system_prompt,
    score_job,
    score_jobs,
)
from tests.factories import make_job

RESUME = Resume(name="Sam Sample", skills=["Python", "SQL"])


class FakeLLM:
    """Gives prepared replies in order, raising any that are exceptions."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def complete(self, system, user, reply_type):
        self.prompts.append((system, user))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def make_assessment(score=80, evidence=("Python",)) -> FitAssessment:
    matches = [{"requirement": quote, "evidence": quote} for quote in evidence]
    return FitAssessment(score=score, summary="Good fit.", matches=matches, gaps=[])


def test_system_prompt_contains_the_resume():
    assert "<resume>\nSkills: Python\n</resume>" in build_system_prompt("Skills: Python")


def test_job_prompt_contains_the_posting():
    prompt = build_job_prompt(make_job(location="New York", description="Build APIs"))
    assert "Title: Backend Engineer" in prompt
    assert "Location: New York" in prompt
    assert "Build APIs" in prompt


def test_job_prompt_shortens_very_long_descriptions():
    prompt = build_job_prompt(make_job(description="x" * (MAX_DESCRIPTION_CHARS + 500)))
    assert prompt.count("x") == MAX_DESCRIPTION_CHARS


def test_score_job_separates_unsupported_claims():
    llm = FakeLLM(make_assessment(evidence=["Python", "Ten years of Kubernetes"]))
    scored = score_job(llm, RESUME, make_job())
    assert [match.evidence for match in scored.assessment.matches] == ["Python"]
    assert [match.evidence for match in scored.unverified_matches] == ["Ten years of Kubernetes"]
    assert scored.assessment.score == 80


def test_score_job_does_not_send_the_name():
    llm = FakeLLM(make_assessment())
    score_job(llm, RESUME, make_job())
    assert "Sam Sample" not in "".join(llm.prompts[0])


def test_score_jobs_returns_the_best_first():
    llm = FakeLLM(make_assessment(score=40), make_assessment(score=90))
    result = score_jobs(llm, RESUME, [make_job(external_id="1"), make_job(external_id="2")])
    assert [scored.job.external_id for scored in result.scored] == ["2", "1"]
    assert result.stop_reason is None


def test_score_jobs_continues_after_one_failure():
    llm = FakeLLM(LLMError("bad reply"), make_assessment())
    result = score_jobs(llm, RESUME, [make_job(external_id="1"), make_job(external_id="2")])
    assert len(result.scored) == 1
    assert result.errors == {"lever:acme:1": "bad reply"}
    assert result.unscored == []


def test_score_jobs_stops_when_the_model_is_unavailable():
    jobs = [make_job(external_id=str(number)) for number in range(3)]
    llm = FakeLLM(make_assessment(), LLMUnavailableError("limit reached"))
    result = score_jobs(llm, RESUME, jobs)
    assert len(result.scored) == 1
    assert result.unscored == jobs[1:]
    assert result.stop_reason == "limit reached"
