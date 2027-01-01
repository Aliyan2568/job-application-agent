"""Identify scores, so no job is scored twice."""

import hashlib

from app.schemas.job import Job
from app.schemas.resume import Resume
from app.services.resume_text import resume_to_text
from app.services.scoring import build_job_prompt, build_system_prompt


def score_fingerprint(job: Job, resume: Resume, model: str) -> str:
    """Return an ID for everything that affects a score.

    Editing the resume, the posting, the instructions, or the model changes the ID,
    so outdated scores are never reused.
    """
    parts = [job.key, model, build_system_prompt(resume_to_text(resume)), build_job_prompt(job)]
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()
