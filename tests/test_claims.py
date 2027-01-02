"""Tests for finding unsupported claims. No real requests are made."""

import pytest

from app.services.claims import find_new_names, find_new_numbers

SOURCE = "Built a FastAPI service that handles 1,500 requests with Python and an internal API"


@pytest.mark.parametrize(
    ("statement", "expected"),
    [
        ("Handled 1500 requests", []),
        ("Handled 1,500 requests", []),
        ("Improved speed by 40%", ["40"]),
        ("Handled 15 requests", ["15"]),
        ("Built a service", []),
    ],
)
def test_find_new_numbers(statement, expected):
    assert find_new_numbers(statement, SOURCE) == expected


@pytest.mark.parametrize(
    ("statement", "expected"),
    [
        ("Developed a Python service using FastAPI", []),
        ("Developed internal APIs", []),
        ("Built a service on AWS with Kubernetes", ["AWS", "Kubernetes"]),
        ("Designed a REST API", ["REST"]),
        ("Wrote services in C++ and C#", ["C++", "C#"]),
        ("Built a service. Improved Python code", []),  # new sentence, not a name
        ("GraphQL service built in Python", ["GraphQL"]),
    ],
)
def test_find_new_names(statement, expected):
    assert find_new_names(statement, SOURCE) == expected
