"""Data models for how well a job fits the resume."""

from pydantic import Field

from app.schemas.common import NonEmptyStr, StrictModel


class RequirementMatch(StrictModel):
    """A job requirement and the resume quote that supports it."""

    requirement: NonEmptyStr
    evidence: NonEmptyStr = Field(description="Exact quote from the resume")


class FitAssessment(StrictModel):
    """Structured result the LLM returns when it scores one job."""

    score: int = Field(ge=0, le=100, description="Overall fit, where 100 is a perfect match")
    summary: NonEmptyStr = Field(description="One or two sentences explaining the score")
    matches: list[RequirementMatch] = Field(description="Requirements the resume meets")
    gaps: list[NonEmptyStr] = Field(description="Requirements the resume does not show")
