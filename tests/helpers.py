"""Helpers shared by the job board tests."""

import json
from pathlib import Path
from typing import Any

import httpx

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> Any:
    """Return the contents of a JSON file in tests/fixtures."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def client_returning(body: Any, requests: list[httpx.Request] | None = None) -> httpx.Client:
    """Return a client that answers every request with body, recording requests if given a list."""

    def handler(request: httpx.Request) -> httpx.Response:
        if requests is not None:
            requests.append(request)
        return httpx.Response(200, json=body)

    return httpx.Client(transport=httpx.MockTransport(handler))
