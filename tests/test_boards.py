"""Tests for fetching from any job board. No real requests are made."""

import pytest

from app.schemas.common import JobSource
from app.schemas.preferences import CompanyBoard
from app.sources.boards import FETCHERS, fetch_board
from tests.helpers import client_returning, load_fixture


def make_board(source: str, board: str = "acme") -> CompanyBoard:
    return CompanyBoard(company="Acme", source=source, board=board)


def test_every_source_has_a_client():
    assert set(FETCHERS) == set(JobSource)


@pytest.mark.parametrize(
    ("source", "fixture"),
    [
        ("greenhouse", "greenhouse_jobs.json"),
        ("lever", "lever_postings.json"),
        ("ashby", "ashby_jobs.json"),
    ],
)
def test_fetch_board_uses_the_matching_client(source, fixture):
    jobs = fetch_board(client_returning(load_fixture(fixture)), make_board(source))
    assert [job.source for job in jobs] == [source, source]
