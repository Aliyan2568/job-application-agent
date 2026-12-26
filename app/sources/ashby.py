"""Client for the public Ashby job board API."""

from typing import Any
from urllib.parse import quote

import httpx

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources.html_text import html_to_text
from app.sources.http_client import SourceError, get_json
from app.sources.parsing import parse_postings
from app.sources.seniority import read_seniority
from app.sources.work_mode import read_work_mode

API_URL = "https://api.ashbyhq.com/posting-api/job-board"


def fetch_jobs(client: httpx.Client, board: CompanyBoard) -> list[Job]:
    """Return every publicly listed posting on a company's Ashby board."""
    url = f"{API_URL}/{quote(board.board, safe='')}"
    data = get_json(client, url)
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise SourceError(f"{url}: unexpected response format")
    return parse_postings(filter(_is_listed, data["jobs"]), board, parse_job)


def parse_job(posting: dict[str, Any], board: CompanyBoard) -> Job:
    """Convert one Ashby posting to the common job format."""
    locations = [posting.get("location") or ""]
    locations += [place["location"] for place in posting.get("secondaryLocations") or []]
    location = "; ".join(locations)
    return Job(
        source=JobSource.ASHBY,
        board=board.board,
        external_id=posting["id"],
        company=board.company,
        title=posting["title"],
        url=posting["jobUrl"],
        description=html_to_text(posting.get("descriptionHtml") or ""),
        location=location,
        department=posting.get("department") or posting.get("team") or "",
        # isRemote is ignored because Ashby also sets it on hybrid jobs
        work_mode=read_work_mode(posting.get("workplaceType"), location),
        seniority=read_seniority(posting.get("employmentType"), posting["title"]),
        posted_at=posting.get("publishedAt"),
    )


def _is_listed(posting: Any) -> bool:
    """Return False for postings the company shares only by direct link."""
    return not (isinstance(posting, dict) and posting.get("isListed") is False)
