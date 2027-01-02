"""Find claims in drafted text that the resume does not support."""

import re

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def find_new_numbers(statement: str, source: str) -> list[str]:
    """Return numbers in the statement that are not in the source."""
    known = {_plain_number(number) for number in NUMBER.findall(source)}
    numbers = NUMBER.findall(statement)
    return [number for number in numbers if _plain_number(number) not in known]


def _plain_number(number: str) -> str:
    return number.replace(",", "")
