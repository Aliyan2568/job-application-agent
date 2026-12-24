"""Client for the public Greenhouse job board API."""

from html import unescape
from typing import Any

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources.html_text import html_to_text
from app.sources.work_mode import detect_work_mode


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
