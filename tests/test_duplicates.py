"""Tests for duplicate removal."""

from app.services.duplicates import remove_duplicates
from tests.factories import make_job


def test_same_posting_is_kept_once():
    assert len(remove_duplicates([make_job(), make_job()])) == 1


def test_same_job_posted_in_two_cities_keeps_the_first():
    jobs = [
        make_job(external_id="1", location="New York", description="Build APIs"),
        make_job(external_id="2", location="Denver", description="Build APIs"),
    ]
    assert remove_duplicates(jobs) == jobs[:1]


def test_same_title_with_different_description_is_kept():
    jobs = [
        make_job(external_id="1", description="Payments team"),
        make_job(external_id="2", description="Search team"),
    ]
    assert remove_duplicates(jobs) == jobs


def test_same_job_text_at_another_company_is_kept():
    jobs = [
        make_job(description="Build APIs"),
        make_job(board="other", company="Other", description="Build APIs"),
    ]
    assert remove_duplicates(jobs) == jobs


def test_jobs_without_descriptions_are_not_assumed_equal():
    jobs = [make_job(external_id="1"), make_job(external_id="2")]
    assert remove_duplicates(jobs) == jobs
