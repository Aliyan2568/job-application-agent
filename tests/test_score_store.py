"""Tests for saved scores."""

import pytest

from app.schemas.resume import Resume
from app.services.score_store import score_fingerprint
from tests.factories import make_job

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
