"""Check that quotes from the language model really appear in the resume."""

import re

# Models often swap straight punctuation for typographic versions
PUNCTUATION = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "‐": "-", "‑": "-", "–": "-"})


def is_quoted_from(quote: str, text: str) -> bool:
    """Return True if the quote is in one line of the text, as whole words.

    Case, spacing, and surrounding punctuation are ignored.
    """
    wanted = _normalize(quote).strip(" .,;:\"'-")
    if not wanted:
        return False
    pattern = re.compile(rf"(?<!\w){re.escape(wanted)}(?!\w)")
    return any(pattern.search(_normalize(line)) for line in text.splitlines())


def _normalize(text: str) -> str:
    return " ".join(text.translate(PUNCTUATION).casefold().split())
