import json
from pathlib import Path

import pytest
import requests

import fetch

FIXTURES = Path(__file__).parent / "fixtures"


def fake_response(path, status=200):
    """A real requests.Response, filled from a saved file instead of the internet."""
    resp = requests.Response()
    resp.status_code = status
    resp._content = (FIXTURES / path).read_bytes()
    return resp


def test_load_vendors(tmp_path):
    vendors_file = tmp_path / "vendors.yaml"
    vendors_file.write_text("vendors:\n  - name: demo\n    url: https://example.com\n")

    vendors = fetch.load_vendors(vendors_file)

    assert vendors == [{"name": "demo", "url": "https://example.com"}]


def test_fetch_returns_parsed_json(monkeypatch):
    monkeypatch.setattr(fetch.requests, "get",
                        lambda url, timeout: fake_response("github_incidents.json"))

    data = fetch.fetch("https://example.com")

    assert len(data["incidents"]) == 50


def test_fetch_retries_then_raises(monkeypatch):
    calls = []

    def always_fails(url, timeout):
        calls.append(url)
        raise requests.ConnectionError("network down")

    monkeypatch.setattr(fetch.requests, "get", always_fails)
    monkeypatch.setattr(fetch.time, "sleep", lambda seconds: None)   # don't really wait

    with pytest.raises(requests.ConnectionError):
        fetch.fetch("https://example.com", attempts=3)

    assert len(calls) == 3
def test_fetch_malformed_json_raises(monkeypatch):
    monkeypatch.setattr(fetch.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fetch.requests, "get",
                            lambda url, timeout: fake_response("malformed.json"))
    with pytest.raises(requests.JSONDecodeError):
        fetch.fetch("https://example.com")
def test_save_writes_vendor_and_date_path(tmp_path, monkeypatch):
    # PREPARE: work inside the temporary folder, not your real repo
    monkeypatch.chdir(tmp_path)
    # RUN: save some small data
    out = fetch.save("demo", {"incidents": []}, "2026-12-01")

    # CHECK 1: the returned path is raw/demo/2026-12-01.json
    assert out == Path("raw/demo/2026-12-01.json")
    # CHECK 2: the file contains the same data we saved
    assert json.loads(out.read_text()) == {"incidents": []}