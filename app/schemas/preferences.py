"""Data models for what jobs to look for and where."""

from typing import Self

from pydantic import Field, model_validator

from app.schemas.common import JobSource, NonEmptyStr, Seniority, StrictModel


class CompanyBoard(StrictModel):
    """A company and where its postings are published."""

    company: NonEmptyStr
    source: JobSource
    board: NonEmptyStr  # company's identifier on the job board, as used in API URLs


class SearchPreferences(StrictModel):
    """Which companies to check and which postings to keep.

    An empty list means no restriction.
    """

    companies: list[CompanyBoard] = Field(min_length=1)
    title_keywords: list[NonEmptyStr] = Field(default_factory=list)
    excluded_title_keywords: list[NonEmptyStr] = Field(default_factory=list)
    locations: list[NonEmptyStr] = Field(default_factory=list)
    include_remote: bool = True
    remote_regions: list[NonEmptyStr] = Field(default_factory=list)
    seniority_levels: list[Seniority] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_unique_boards(self) -> Self:
        """Reject repeated boards, which would fetch the same jobs twice."""
        seen = set()
        for entry in self.companies:
            board = (entry.source, entry.board)
            if board in seen:
                raise ValueError(f"duplicate board: {entry.source}/{entry.board}")
            seen.add(board)
        return self
