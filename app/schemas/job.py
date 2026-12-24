"""Data model for a job posting."""

from pydantic import AwareDatetime, HttpUrl

from app.schemas.common import JobSource, NonEmptyStr, Seniority, StrictModel, WorkMode


class Job(StrictModel):
    """A posting in one common format, whichever job board it came from."""

    source: JobSource
    board: NonEmptyStr  # company's identifier on the job board, as used in API URLs
    external_id: NonEmptyStr  # posting ID assigned by the job board
    company: NonEmptyStr
    title: NonEmptyStr
    url: HttpUrl
    description: str = ""
    location: str = ""
    department: str = ""
    work_mode: WorkMode = WorkMode.UNKNOWN
    seniority: Seniority = Seniority.UNKNOWN
    posted_at: AwareDatetime | None = None

    @property
    def key(self) -> str:
        """Stable identifier for spotting the same posting across runs."""
        return f"{self.source}:{self.board}:{self.external_id}"
