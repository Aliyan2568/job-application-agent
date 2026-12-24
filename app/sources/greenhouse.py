"""Client for the public Greenhouse job board API."""

import logging
from html import unescape
from typing import Any
from urllib.parse import quote

import httpx

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources.html_text import html_to_text
from app.sources.http_client import SourceError, get_json
from app.sources.work_mode import detect_work_mode

API_URL = "https://boards-api.greenhouse.io/v1/boards"

logger = logging.getLogger(__name__)


def fetch_jobs(client: httpx.Client, board: CompanyBoard) -> list[Job]:
    """Return every open posting on a company's Greenhouse board."""
    url = f"{API_URL}/{quote(board.board, safe='')}/jobs"
    data = get_json(client, url, params={"content": "true"})
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise SourceError(f"{url}: unexpected response format")

    jobs = []
    for posting in data["jobs"]:
        try:
            jobs.append(parse_job(posting, board))
        except (KeyError, TypeError, AttributeError, ValueError) as error:
            # One malformed posting should not hide the rest of the board
            logger.warning(
                "Skipped a malformed posting on %s: %s", board.board, type(error).__name__
            )
    return jobs


def parse_job(posting: dict[str, Any], board: CompanyBoard) -> Job:
    """Convert one Greenhouse posting to the common job format."""
    location = ((posting.get("location") or {}).get("name") or "").strip()
    if location.upper() == "N/A":
        location = ""
    departments = posting.get("departments") or []
    return Job(
        source=JobSource.GREENHOUSE,
        board=board.board,
        external_id=str(posting["id"]),
        company=board.company,
        title=posting["title"],
        url=posting["absolute_url"],
        # Greenhouse escapes the HTML itself, so unescape it before parsing
        description=html_to_text(unescape(posting.get("content") or "")),
        location=location,
        department=", ".join(department["name"].strip() for department in departments),
        work_mode=detect_work_mode(location),
        posted_at=posting.get("first_published"),
    )
