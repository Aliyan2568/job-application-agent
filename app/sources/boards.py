"""Fetch jobs from any supported job board."""

import httpx

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources import ashby, greenhouse, lever

FETCHERS = {
    JobSource.GREENHOUSE: greenhouse.fetch_jobs,
    JobSource.LEVER: lever.fetch_jobs,
    JobSource.ASHBY: ashby.fetch_jobs,
}


def fetch_board(client: httpx.Client, board: CompanyBoard) -> list[Job]:
    """Return every open posting on one board, whichever provider hosts it."""
    return FETCHERS[board.source](client, board)
