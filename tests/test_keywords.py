"""Tests for keyword matching."""

import pytest

from app.services.keywords import contains_keyword


@pytest.mark.parametrize(
    ("text", "keyword"),
    [
        ("Senior Software Engineer", "software engineer"),
        ("Software Engineering Intern", "software engineer"),
        ("Software Engineers", "SOFTWARE ENGINEER"),
        ("Full-Stack Developer", "full stack"),
        ("Full  Stack Developer", "full-stack"),
        ("C++ Developer", "c++"),
        ("Engineer (Backend)", "backend"),
    ],
)
def test_keyword_found(text, keyword):
    assert contains_keyword(text, keyword)


@pytest.mark.parametrize(
    ("text", "keyword"),
    [
        ("JavaScript Developer", "java"),
        ("International Sales", "intern"),
        ("Software Sales Engineer", "software engineer"),
        ("", "python"),
    ],
)
def test_keyword_not_found(text, keyword):
    assert not contains_keyword(text, keyword)
