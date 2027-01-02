"""Find claims in drafted text that the resume does not support.

Two checks are combined. Simple rules catch new numbers and names every time, and a
language model catches changes in meaning, such as "helped with" becoming "led".
"""

import re
from collections.abc import Sequence
from typing import NamedTuple

from app.schemas.common import NonEmptyStr, StrictModel
from app.services.llm import LLM

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
WORD = re.compile(r"[^\W_][\w+#]*")
SENTENCE_START = re.compile(r"(?:^|[.!?]\s+)\W*$")

REVIEW_INSTRUCTIONS = """\
You check rewritten resume statements for exaggeration. Each item has the original \
source and a rewritten statement.

For each item, list every claim in the statement that the source does not support:
- skills, tools, numbers, or results the source does not mention
- a bigger role, such as "led" when the source says "helped"
- a wider scope, such as "company-wide" when the source does not say so

Different wording with the same meaning is fine. Return an empty list for a statement \
that is fully supported. Return one review for every item, using its id."""


class Claim(NamedTuple):
    """A drafted statement and the resume text it must be based on."""

    id: int
    statement: str
    source: str


class ClaimReview(StrictModel):
    """The language model's verdict on one claim."""

    id: int
    unsupported: list[NonEmptyStr]


class ClaimReviews(StrictModel):
    """Verdicts on several claims."""

    reviews: list[ClaimReview]


def find_problems(llm: LLM, claims: Sequence[Claim]) -> dict[int, list[str]]:
    """Return the unsupported parts of each claim, by claim ID."""
    if not claims:
        return {}
    reply = llm.complete(REVIEW_INSTRUCTIONS, _build_review_prompt(claims), ClaimReviews)
    reviews = {review.id: review.unsupported for review in reply.reviews}
    return {
        claim.id: _unique(
            [
                *find_new_numbers(claim.statement, claim.source),
                *find_new_names(claim.statement, claim.source),
                # A claim the model skipped has not been checked, so do not trust it
                *reviews.get(claim.id, ["not reviewed"]),
            ]
        )
        for claim in claims
    }


def _unique(problems: list[str]) -> list[str]:
    """Drop problems that both checks found."""
    unique: dict[str, str] = {}
    for problem in problems:
        unique.setdefault(problem.casefold(), problem)
    return list(unique.values())


def _build_review_prompt(claims: Sequence[Claim]) -> str:
    return "\n\n".join(
        f"Item {claim.id}\nSource: {claim.source}\nStatement: {claim.statement}"
        for claim in claims
    )


def find_new_numbers(statement: str, source: str) -> list[str]:
    """Return numbers in the statement that are not in the source."""
    known = {_plain_number(number) for number in NUMBER.findall(source)}
    numbers = NUMBER.findall(statement)
    return [number for number in numbers if _plain_number(number) not in known]


def _plain_number(number: str) -> str:
    return number.replace(",", "")


def find_new_names(statement: str, source: str) -> list[str]:
    """Return names, such as tools and acronyms, that are not in the source.

    A capital letter marks a name, except in the first word of a sentence.
    """
    known = {_singular(word) for word in WORD.findall(source)}
    return [
        match.group()
        for match in WORD.finditer(statement)
        if _is_name(match, statement) and _singular(match.group()) not in known
    ]


def _is_name(match: re.Match[str], statement: str) -> bool:
    word = match.group()
    if word[0].isdigit():
        return False
    if any(character.isupper() for character in word[1:]) or "+" in word or "#" in word:
        return True
    return word[0].isupper() and not SENTENCE_START.search(statement[: match.start()])


def _singular(word: str) -> str:
    return word.casefold().removesuffix("s")
