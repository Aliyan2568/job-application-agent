"""Keyword matching for job titles."""

import re


def contains_keyword(text: str, keyword: str) -> bool:
    """Return True if the keyword appears in the text as whole words.

    Case and hyphens are ignored, and plurals and "-ing" forms count, so
    "software engineer" also finds "Software Engineering Intern".
    """
    pattern = rf"(?<!\w){re.escape(_normalize(keyword))}(?:s|ing)?(?!\w)"
    return re.search(pattern, _normalize(text)) is not None


def _normalize(text: str) -> str:
    """Lowercase the text and turn hyphens and repeated spaces into single spaces."""
    return " ".join(re.sub(r"[-\u2010-\u2015]", " ", text.lower()).split())
