"""Posting conversion shared by the job board clients."""

import logging
from collections.abc import Callable, Iterable
from typing import Any

from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard

logger = logging.getLogger(__name__)


def parse_postings(
    postings: Iterable[Any],
    board: CompanyBoard,
    parse_job: Callable[[Any, CompanyBoard], Job],
) -> list[Job]:
    """Convert raw postings to jobs, skipping any that are malformed."""
    jobs = []
    for posting in postings:
        try:
            jobs.append(parse_job(posting, board))
        except (KeyError, TypeError, AttributeError, ValueError) as error:
            # One malformed posting should not hide the rest of the board
            logger.warning(
                "Skipped a malformed posting on %s/%s: %s",
                board.source,
                board.board,
                type(error).__name__,
            )
    return jobs
