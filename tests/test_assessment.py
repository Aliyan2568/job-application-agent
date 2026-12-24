"""Tests for the fit assessment models."""

import pytest
from pydantic import ValidationError

from app.schemas.assessment import FitAssessment


def make_assessment(**overrides) -> FitAssessment:
    fields = {
        "score": 80,
        "summary": "Strong Python match.",
        "matches": [{"requirement": "Python", "evidence": "Built an API in Python"}],
        "gaps": ["Kubernetes"],
    }
    return FitAssessment(**(fields | overrides))


@pytest.mark.parametrize("score", [0, 100])
def test_score_limits_are_allowed(score):
    assert make_assessment(score=score).score == score


@pytest.mark.parametrize("score", [-1, 101])
def test_score_outside_limits_is_rejected(score):
    with pytest.raises(ValidationError):
        make_assessment(score=score)


def test_match_without_evidence_is_rejected():
    with pytest.raises(ValidationError):
        make_assessment(matches=[{"requirement": "Python", "evidence": ""}])


def test_every_field_is_required():
    schema = FitAssessment.model_json_schema()
    assert set(schema["required"]) == {"score", "summary", "matches", "gaps"}
