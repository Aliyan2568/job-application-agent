"""Tests for finding unsupported claims. No real requests are made."""

import pytest

from app.services.claims import (
    Claim,
    ClaimReviews,
    find_new_names,
    find_new_numbers,
    find_problems,
)
from tests.fakes import FakeLLM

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


def make_reviews(*reviews) -> ClaimReviews:
    return ClaimReviews(
        reviews=[{"id": number, "unsupported": unsupported} for number, unsupported in reviews]
    )


def test_find_problems_combines_rules_and_review():
    claims = [
        Claim(1, "Led work on AWS for 20 teams", "Helped with deployments"),
        Claim(2, "Assisted with deployments", "Helped with deployments"),
    ]
    llm = FakeLLM(make_reviews((1, ["led", "aws"]), (2, [])))
    assert find_problems(llm, claims) == {1: ["20", "AWS", "led"], 2: []}


def test_skipped_claim_is_not_trusted():
    llm = FakeLLM(make_reviews())
    assert find_problems(llm, [Claim(1, "Wrote tests", "Wrote tests")]) == {1: ["not reviewed"]}


def test_nothing_to_check_makes_no_request():
    llm = FakeLLM()
    assert find_problems(llm, []) == {}
    assert llm.prompts == []
