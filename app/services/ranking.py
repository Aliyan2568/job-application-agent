"""Rank jobs by fit, reusing saved scores."""

from collections.abc import Callable, Sequence

from app.schemas.assessment import ScoredJob
from app.schemas.job import Job
from app.schemas.resume import Resume
from app.services.llm import LLM, LLMUnavailableError
from app.services.score_store import ScoreStore, score_fingerprint
from app.services.scoring import ScoringResult, score_jobs, sort_by_score


def rank_jobs(
    jobs: Sequence[Job],
    resume: Resume,
    model: str,
    store: ScoreStore,
    create_llm: Callable[[], LLM],
    max_new: int,
    on_scored: Callable[[ScoredJob], None] = lambda scored: None,
) -> ScoringResult:
    """Return every scored job, best first, after scoring up to max_new new ones.

    The language model is created only when a job needs it, so saved scores can be
    shown without an API key.
    """
    saved, new = [], []
    for job in jobs:
        scored = store.get(score_fingerprint(job, resume, model))
        if scored:
            # Keep current details, such as the link, next to the saved score
            saved.append(scored.model_copy(update={"job": job}))
        else:
            new.append(job)

    def save_score(scored: ScoredJob) -> None:
        store.save(score_fingerprint(scored.job, resume, model), scored)
        on_scored(scored)

    result = ScoringResult(unscored=new[:max_new])
    if result.unscored:
        try:
            result = score_jobs(create_llm(), resume, result.unscored, save_score)
        except LLMUnavailableError as error:
            result.stop_reason = str(error)
    result.scored = sort_by_score(saved + result.scored)
    result.unscored += new[max_new:]
    return result
