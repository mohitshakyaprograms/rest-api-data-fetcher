"""HTTP fetching layer.

Fetches JSON from public REST APIs with timeouts, retries on transient
server errors, and clear exceptions for client errors.
"""
import time

import requests


class FetchError(Exception):
    """Raised when an API request fails after all retries."""


def fetch_json(url, timeout=10, retries=3, backoff=1.0, session=None):
    """GET `url` and return the parsed JSON body.

    - Retries on 5xx responses and connection errors (exponential backoff).
    - Raises FetchError immediately on 4xx responses (the request itself
      is wrong, so retrying would not help).
    """
    client = session or requests
    last_error = None

    for attempt in range(1, retries + 1):
        try:
            response = client.get(url, timeout=timeout)
        except requests.RequestException as exc:
            last_error = exc
        else:
            if response.status_code == 200:
                return response.json()
            if 400 <= response.status_code < 500:
                raise FetchError(
                    f"GET {url} failed with client error {response.status_code}"
                )
            last_error = FetchError(
                f"GET {url} failed with server error {response.status_code}"
            )

        if attempt < retries:
            time.sleep(backoff * attempt)

    raise FetchError(f"GET {url} failed after {retries} attempts: {last_error}")
