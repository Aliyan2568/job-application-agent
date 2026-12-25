"""Client for the public Ashby job board API."""

from typing import Any

from app.schemas.common import JobSource
from app.schemas.job import Job
from app.schemas.preferences import CompanyBoard
from app.sources.html_text import html_to_text
from app.sources.work_mode import read_work_mode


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
        posted_at=posting.get("publishedAt"),
    )
