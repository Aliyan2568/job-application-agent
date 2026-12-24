"""Tests for the shared HTTP helpers. No real requests are made."""

import httpx
import pytest

from app.sources import http_client
from app.sources.http_client import SourceError, create_client, get_json

URL = "https://example.com/jobs"


def client_returning(*responses):
    """Return a client that gives each response in turn, raising any exceptions."""
    remaining = iter(responses)

    def handler(request):
        response = next(remaining)
        if isinstance(response, Exception):
            raise response
        return response

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_client_has_a_timeout():
    with create_client() as client:
        assert client.timeout.read == http_client.TIMEOUT_SECONDS


def test_returns_json_body():
    client = client_returning(httpx.Response(200, json={"jobs": []}))
    assert get_json(client, URL) == {"jobs": []}


def test_not_found_suggests_checking_the_board():
    with pytest.raises(SourceError, match="check the board name"):
        get_json(client_returning(httpx.Response(404)), URL)


def test_other_error_status_is_reported():
    with pytest.raises(SourceError, match="HTTP 403"):
        get_json(client_returning(httpx.Response(403)), URL)


def test_invalid_json_is_reported():
    with pytest.raises(SourceError, match="not valid JSON"):
        get_json(client_returning(httpx.Response(200, text="<html>")), URL)


@pytest.fixture
def waits(monkeypatch):
    """Record retry waits instead of sleeping."""
    recorded = []
    monkeypatch.setattr(http_client.time, "sleep", recorded.append)
    return recorded


@pytest.mark.parametrize("failure", [httpx.Response(503), httpx.ConnectError("offline")])
def test_temporary_failure_is_retried(waits, failure):
    client = client_returning(failure, httpx.Response(200, json=[1]))
    assert get_json(client, URL) == [1]
    assert waits == [1]


def test_gives_up_after_three_attempts(waits):
    client = client_returning(*[httpx.Response(500)] * 3)
    with pytest.raises(SourceError, match="HTTP 500 after 3 attempts"):
        get_json(client, URL)
    assert waits == [1, 3]


@pytest.mark.parametrize(("header", "expected"), [("5", 5), ("9999", 30), ("soon", 1)])
def test_retry_after_header(waits, header, expected):
    limited = httpx.Response(429, headers={"Retry-After": header})
    get_json(client_returning(limited, httpx.Response(200, json=[])), URL)
    assert waits == [expected]
