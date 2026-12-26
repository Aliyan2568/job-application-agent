"""Client for the public Lever postings API."""

from datetime import UTC, datetime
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

API_URL = "https://api.lever.co/v0/postings"


def fetch_jobs(client: httpx.Client, board: CompanyBoard) -> list[Job]:
    """Return every open posting on a company's Lever board."""
    url = f"{API_URL}/{quote(board.board, safe='')}"
    data = get_json(client, url, params={"mode": "json"})
    if not isinstance(data, list):
        raise SourceError(f"{url}: unexpected response format")
    return parse_postings(data, board, parse_job)


def parse_job(posting: dict[str, Any], board: CompanyBoard) -> Job:
    """Convert one Lever posting to the common job format."""
    categories = posting.get("categories") or {}
    locations = categories.get("allLocations") or [categories.get("location") or ""]
    location = "; ".join(locations)
    created_at = posting.get("createdAt")  # milliseconds since 1970
    return Job(
        source=JobSource.LEVER,
        board=board.board,
        external_id=posting["id"],
        company=board.company,
        title=posting["text"],
        url=posting["hostedUrl"],
        description=_description(posting),
        location=location,
        department=categories.get("department") or categories.get("team") or "",
        work_mode=read_work_mode(posting.get("workplaceType"), location),
        seniority=read_seniority(categories.get("commitment"), posting["text"]),
        posted_at=datetime.fromtimestamp(created_at / 1000, UTC) if created_at else None,
    )


def _description(posting: dict[str, Any]) -> str:
    """Join the intro, the titled lists such as requirements, and the closing text."""
    sections = [posting.get("description") or ""]
    for section in posting.get("lists") or []:
        sections.append(f"<h3>{section['text']}</h3><ul>{section['content']}</ul>")
    sections.append(posting.get("additional") or "")
    return html_to_text("<br>".join(sections))
