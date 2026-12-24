"""HTTP helpers shared by the job board clients."""

from typing import Any

import httpx

TIMEOUT_SECONDS = 30


class SourceError(Exception):
    """A job board could not be read."""


def create_client() -> httpx.Client:
    """Return an HTTP client configured for job board APIs."""
    return httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=True)


def get_json(client: httpx.Client, url: str, params: dict[str, str] | None = None) -> Any:
    """Fetch a URL and return its JSON body."""
    try:
        response = client.get(url, params=params)
    except httpx.RequestError as error:
        raise SourceError(f"{url}: request failed ({type(error).__name__})") from error
    return _read_json(response, url)


def _read_json(response: httpx.Response, url: str) -> Any:
    if response.status_code == 404:
        raise SourceError(f"{url}: not found, check the board name")
    if not response.is_success:
        raise SourceError(f"{url}: HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as error:
        raise SourceError(f"{url}: response is not valid JSON") from error
