"""Format jobs as text for the terminal."""

from app.schemas.assessment import ScoredJob
from app.schemas.common import Seniority, WorkMode
from app.schemas.job import Job


def format_job(job: Job) -> str:
    """Return a job as three lines: title, details, and link."""
    details = [job.location or "Location not stated"]
    if job.work_mode is not WorkMode.UNKNOWN:
        details.append(job.work_mode)
    if job.seniority is not Seniority.UNKNOWN:
        details.append(job.seniority)
    if job.posted_at:
        details.append(f"posted {job.posted_at:%Y-%m-%d}")
    lines = [f"{job.title} at {job.company}", f"  {' | '.join(details)}", f"  {job.url}"]
    return "\n".join(map(_printable, lines))


def format_scored_job(scored: ScoredJob) -> str:
    """Return a job with its score and the reasons for it."""
    assessment = scored.assessment
    lines = [f"  {assessment.summary}"]
    if assessment.matches:
        met = "; ".join(match.requirement for match in assessment.matches)
        lines.append(f"  Meets: {met}")
    if assessment.gaps:
        lines.append(f"  Gaps: {'; '.join(assessment.gaps)}")
    if scored.unverified_matches:
        claims = "; ".join(match.requirement for match in scored.unverified_matches)
        lines.append(f"  Not backed by your resume: {claims}")
    reasons = "\n".join(map(_printable, lines))
    return f"[{assessment.score}] {format_job(scored.job)}\n{reasons}"


def _printable(text: str) -> str:
    """Drop control characters, which could otherwise change the terminal."""
    return "".join(character for character in text if character.isprintable())
