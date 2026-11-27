import pytest
import requests

from src.fetcher import FetchError, fetch_json


class FakeResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = 0

    def get(self, url, timeout=None):
        self.calls += 1
        item = self._responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def test_fetch_json_returns_payload_on_200():
    session = FakeSession([FakeResponse(200, [{"id": 1}])])
    assert fetch_json("https://example.test/x", session=session) == [{"id": 1}]


def test_fetch_json_raises_immediately_on_404():
    session = FakeSession([FakeResponse(404)])
    with pytest.raises(FetchError):
        fetch_json("https://example.test/x", session=session)
    assert session.calls == 1  # client errors are not retried


def test_fetch_json_retries_on_500_then_succeeds():
    session = FakeSession([FakeResponse(500), FakeResponse(200, {"ok": True})])
    result = fetch_json("https://example.test/x", backoff=0, session=session)
    assert result == {"ok": True}
    assert session.calls == 2


def test_fetch_json_raises_after_exhausting_retries_on_connection_error():
    session = FakeSession([requests.ConnectionError("down")] * 3)
    with pytest.raises(FetchError):
        fetch_json("https://example.test/x", retries=3, backoff=0, session=session)
    assert session.calls == 3
