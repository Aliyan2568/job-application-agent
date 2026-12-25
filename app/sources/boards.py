"""Fetch jobs from any supported job board."""

from collections.abc import Iterable
from dataclasses import dataclass, field

import httpx

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources import ashby, greenhouse, lever
from app.sources.http_client import SourceError

FETCHERS = {
    JobSource.GREENHOUSE: greenhouse.fetch_jobs,
    JobSource.LEVER: lever.fetch_jobs,
    JobSource.ASHBY: ashby.fetch_jobs,
}


@dataclass
class FetchResult:
    """Jobs found, plus an error message for each board that failed."""

    jobs: list[Job] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)


def fetch_board(client: httpx.Client, board: CompanyBoard) -> list[Job]:
    """Return every open posting on one board, whichever provider hosts it."""
    return FETCHERS[board.source](client, board)


def fetch_boards(client: httpx.Client, boards: Iterable[CompanyBoard]) -> FetchResult:
    """Fetch several boards, continuing when one of them fails."""
    result = FetchResult()
    for board in boards:
        try:
            result.jobs += fetch_board(client, board)
        except SourceError as error:
            result.errors[f"{board.source}/{board.board}"] = str(error)
    return result
