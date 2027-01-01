"""Save scores in SQLite, so no job is scored twice."""

import hashlib
import sqlite3
from pathlib import Path
from typing import Self

from pydantic import ValidationError

from app.schemas.assessment import ScoredJob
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


class ScoreStore:
    """Saved scores, looked up by fingerprint. Use as a context manager."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(path)
        try:
            with self._connection:
                self._connection.execute(
                    "CREATE TABLE IF NOT EXISTS scores ("
                    "fingerprint TEXT PRIMARY KEY, scored_job TEXT NOT NULL, "
                    "scored_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
                )
        except sqlite3.Error:
            self._connection.close()
            raise

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exception: object) -> None:
        self._connection.close()

    def get(self, fingerprint: str) -> ScoredJob | None:
        """Return a saved score, or None if there is no usable one."""
        row = self._connection.execute(
            "SELECT scored_job FROM scores WHERE fingerprint = ?", (fingerprint,)
        ).fetchone()
        if row is None:
            return None
        try:
            return ScoredJob.model_validate_json(row[0])
        except ValidationError:
            # Saved by an older version with a different format, so score it again
            return None

    def save(self, fingerprint: str, scored: ScoredJob) -> None:
        """Save a score, replacing any earlier one."""
        with self._connection:
            self._connection.execute(
                "INSERT OR REPLACE INTO scores (fingerprint, scored_job) VALUES (?, ?)",
                (fingerprint, scored.model_dump_json()),
            )
