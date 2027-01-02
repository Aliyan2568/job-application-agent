"""Find claims in drafted text that the resume does not support."""

import re

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
WORD = re.compile(r"[^\W_][\w+#]*")
SENTENCE_START = re.compile(r"(?:^|[.!?]\s+)\W*$")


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
