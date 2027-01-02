"""Data models for drafted application materials."""

from app.schemas.common import NonEmptyStr, StrictModel
from app.schemas.resume import Resume


class BulletChange(StrictModel):
    """A suggested rewrite of one resume bullet."""

    heading: NonEmptyStr  # the job or project the bullet belongs to
    original: NonEmptyStr
    suggested: NonEmptyStr
    problems: list[NonEmptyStr]  # claims the original does not support

    @property
    def accepted(self) -> bool:
        """Return True if the rewrite is used in the tailored resume."""
        return not self.problems


class TailoredResume(StrictModel):
    """A resume adapted to one job, with every suggested change for review."""

    resume: Resume
    changes: list[BulletChange]
