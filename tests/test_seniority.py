"""Tests for seniority detection."""

import pytest

from app.schemas.common import Seniority
from app.sources.seniority import detect_seniority, read_seniority


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Software Engineer Intern (Summer 2027)", Seniority.INTERN),
        ("Security Engineer, Internship", Seniority.INTERN),
        ("Software Engineer, New Grad", Seniority.ENTRY),
        ("Jr. Data Analyst", Seniority.ENTRY),
        ("Entry-Level Developer", Seniority.ENTRY),
        ("Mid-Level Developer", Seniority.MID),
        ("Sr. Automation Engineer", Seniority.SENIOR),
        ("SENIOR ENGINEER", Seniority.SENIOR),
        ("Senior Staff Engineer", Seniority.LEAD),
        ("Fraud Operations Team Lead", Seniority.LEAD),
        ("Director, Data Science", Seniority.LEAD),
        ("Backend Engineer", Seniority.UNKNOWN),
    ],
)
def test_detect_seniority(title, expected):
    assert detect_seniority(title) is expected


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Head of Early Career Recruiting", Seniority.LEAD),
        ("Account Executive, Mid-Market", Seniority.UNKNOWN),
        ("Product Manager", Seniority.UNKNOWN),
        ("Operations Associate", Seniority.UNKNOWN),
        ("International Tax Analyst", Seniority.UNKNOWN),
        ("Staff Accountant", Seniority.UNKNOWN),
        ("Lead Generation Specialist", Seniority.UNKNOWN),
    ],
)
def test_misleading_titles(title, expected):
    assert detect_seniority(title) is expected


@pytest.mark.parametrize(
    ("employment_type", "title", "expected"),
    [
        ("Intern", "Software Engineer", Seniority.INTERN),
        ("Internship", "Software Engineer", Seniority.INTERN),
        ("FullTime", "Senior Engineer", Seniority.SENIOR),
        (None, "Software Engineer, New Grad", Seniority.ENTRY),
    ],
)
def test_read_seniority(employment_type, title, expected):
    assert read_seniority(employment_type, title) is expected
