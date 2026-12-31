"""Format jobs as text for the terminal."""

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


def _printable(text: str) -> str:
    """Drop control characters, which could otherwise change the terminal."""
    return "".join(character for character in text if character.isprintable())
