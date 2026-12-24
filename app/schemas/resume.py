"""Data models for a resume.

Contact details are left out on purpose: scoring does not need them, and
resume text will be sent to an external LLM.
"""

from datetime import date
from typing import Self

from pydantic import Field, model_validator

from app.schemas.common import NonEmptyStr, StrictModel


class Experience(StrictModel):
    """One job held. A missing end date means it is the current job."""

    title: NonEmptyStr
    company: NonEmptyStr
    start_date: date
    end_date: date | None = None
    bullets: list[NonEmptyStr] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_date_order(self) -> Self:
        """Reject jobs that end before they start."""
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date is before start_date")
        return self


class Education(StrictModel):
    """One degree or program."""

    school: NonEmptyStr
    degree: NonEmptyStr
    graduation_year: int | None = Field(default=None, ge=1950, le=2100)


class Project(StrictModel):
    """One personal, school, or open source project."""

    name: NonEmptyStr
    technologies: list[NonEmptyStr] = Field(default_factory=list)
    bullets: list[NonEmptyStr] = Field(default_factory=list)


class Resume(StrictModel):
    """Everything the app is allowed to claim about the applicant."""

    name: NonEmptyStr
    summary: str = ""
    skills: list[NonEmptyStr] = Field(min_length=1)
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
