"""Split free-text job locations into office and remote parts."""

import re
from typing import NamedTuple

# Lowercase "or" only, because "OR" is Oregon
SEPARATORS = re.compile(r"[;,•|/]|\band\b|\bor\b")
REMOTE = re.compile(r"\bremote\b", re.IGNORECASE)


class LocationParts(NamedTuple):
    """Office and remote places named in one location."""

    office: list[str]
    remote: list[str]


def split_location(location: str) -> LocationParts:
    """Separate the places a job names, such as "NYC, US-Remote"."""
    places = [place.strip() for place in SEPARATORS.split(location)]
    return LocationParts(
        office=[place for place in places if place and not REMOTE.search(place)],
        remote=[place for place in places if REMOTE.search(place)],
    )


def is_open_remote(place: str) -> bool:
    """Return True if a remote place names no region, as in "Remote" or "Fully remote"."""
    words = set(re.findall(r"\w+", place.lower()))
    return words <= {"remote", "fully", "anywhere", "worldwide", "global"}
