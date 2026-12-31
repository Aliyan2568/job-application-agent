"""Tests for finding matching jobs. No real requests are made."""

import httpx

from app.schemas.preferences import SearchPreferences
from app.services.search import find_jobs
from tests.helpers import client_returning, load_fixture

LEVER = {"company": "Acme", "source": "lever", "board": "acme"}


def test_find_jobs_filters_and_counts_postings():
    client = client_returning(load_fixture("lever_postings.json"))
    result = find_jobs(client, SearchPreferences(companies=[LEVER], title_keywords=["backend"]))
    assert [job.title for job in result.jobs] == ["Backend Engineer"]
    assert result.checked == 2
    assert result.errors == {}


def test_find_jobs_reports_failed_boards():
    client = httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(404)))
    result = find_jobs(client, SearchPreferences(companies=[LEVER]))
    assert result.jobs == []
    assert list(result.errors) == ["lever/acme"]


def test_newest_jobs_come_first_and_undated_jobs_last():
    old, undated = load_fixture("lever_postings.json")
    new = old | {"id": "new", "text": "New role", "createdAt": old["createdAt"] + 1000}
    result = find_jobs(client_returning([undated, old, new]), SearchPreferences(companies=[LEVER]))
    assert [job.external_id for job in result.jobs] == ["new", old["id"], undated["id"]]
