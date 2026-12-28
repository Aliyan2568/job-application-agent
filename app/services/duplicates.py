"""Remove repeated job postings."""

from collections.abc import Iterable

from app.schemas.job import Job


def remove_duplicates(jobs: Iterable[Job]) -> list[Job]:
    """Keep the first copy of each posting, preserving order.

    Companies often post one job once per city, so jobs with the same company,
    title, and description count as copies. A shared title alone does not, since
    different teams often hire for the same title.
    """
    seen = set()
    unique = []
    for job in jobs:
        identifiers = {job.key}
        if job.description:
            identifiers.add((job.company, job.title.lower(), job.description))
        if seen.isdisjoint(identifiers):
            unique.append(job)
        seen |= identifiers
    return unique
