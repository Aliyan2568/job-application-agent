"""HTTP helpers shared by the job board clients."""

import time
from typing import Any

import httpx

TIMEOUT_SECONDS = 30
RETRY_STATUSES = {429, 500, 502, 503, 504}
RETRY_DELAYS = (1, 3)  # seconds to wait before each retry
MAX_RETRY_AFTER = 30  # longest server-requested wait we accept, in seconds


class SourceError(Exception):
    """A job board could not be read."""


def create_client() -> httpx.Client:
    """Return an HTTP client configured for job board APIs."""
    return httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=True)


def get_json(client: httpx.Client, url: str, params: dict[str, str] | None = None) -> Any:
    """Fetch a URL and return its JSON body, retrying temporary failures."""
    for delay in (*RETRY_DELAYS, None):
        requested_wait = 0
        try:
            response = client.get(url, params=params)
        except httpx.RequestError as error:
            problem = f"request failed ({type(error).__name__})"
        else:
            if response.status_code not in RETRY_STATUSES:
                return _read_json(response, url)
            problem = f"HTTP {response.status_code}"
            requested_wait = _retry_after(response)
        if delay is not None:
            time.sleep(max(delay, requested_wait))
    raise SourceError(f"{url}: {problem} after {len(RETRY_DELAYS) + 1} attempts")


def _read_json(response: httpx.Response, url: str) -> Any:
    if response.status_code == 404:
        raise SourceError(f"{url}: not found, check the board name")
    if not response.is_success:
        raise SourceError(f"{url}: HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as error:
        raise SourceError(f"{url}: response is not valid JSON") from error


def _retry_after(response: httpx.Response) -> int:
    """Return the wait the server asked for, or 0 if it gave no usable number."""
    value = response.headers.get("Retry-After", "")
    return min(int(value), MAX_RETRY_AFTER) if value.isdecimal() else 0
