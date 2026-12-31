"""Tests for checking quotes against the resume."""

import pytest

from app.services.evidence import is_quoted_from

RESUME = """Skills: Python, SQL, JavaScript
- Built a service that validates the team's records
- Wrote tests"""


@pytest.mark.parametrize(
    "quote",
    [
        "Built a service that validates the team's records",
        "built a  service",
        '"Wrote tests."',
        "- Wrote tests",
        "validates the team’s records",
        "Python, SQL",
    ],
)
def test_real_quotes(quote):
    assert is_quoted_from(quote, RESUME)


@pytest.mark.parametrize(
    "quote",
    [
        "Built five services",
        "Java",  # only part of a word
        "records Wrote tests",  # joins two separate lines
        "",
        "...",
    ],
)
def test_invented_quotes(quote):
    assert not is_quoted_from(quote, RESUME)
