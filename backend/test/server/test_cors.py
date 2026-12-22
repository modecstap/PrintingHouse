"""CORS allow-origins parsing and HTTP reflection."""

import pytest
from fastapi.testclient import TestClient

from backend.server.app import create_app
from backend.server.cors import parse_cors_allow_origins
from backend.test.server.conftest import _DummyDatabase, auth_config


__all__ = [
    "test_parse_cors_allow_origins_empty",
    "test_parse_cors_allow_origins_whitespace_only",
    "test_parse_cors_allow_origins_two_with_spaces",
    "test_http_cors_empty_origins_no_wildcard_reflect",
    "test_http_cors_listed_origin_reflects_only_matching",
]


@pytest.mark.parametrize(
    "raw",
    [None, "", "   ", "\t"],
)
def test_parse_cors_allow_origins_empty(raw):
    """parse_cors_allow_origins returns [] for missing or blank input.

    :param raw: input string or None.
    """
    assert parse_cors_allow_origins(raw) == []


def test_parse_cors_allow_origins_whitespace_only():
    """parse_cors_allow_origins returns [] when commas have no non-space parts."""
    assert parse_cors_allow_origins(" , , ") == []


def test_parse_cors_allow_origins_two_with_spaces():
    """parse_cors_allow_origins strips parts and drops empty segments."""
    raw = " https://a.example, http://b.example "
    assert parse_cors_allow_origins(raw) == [
        "https://a.example",
        "http://b.example",
    ]


def test_http_cors_empty_origins_no_wildcard_reflect(auth_config):
    """With no allowed origins, responses do not echo Access-Control-Allow-Origin *."""
    client = TestClient(create_app(auth_config, _DummyDatabase()))
    headers = {"Origin": "http://evil.example"}
    docs = client.get("/docs", headers=headers)
    assert docs.headers.get("access-control-allow-origin") != "*"

    preflight = client.options(
        "/auth/token",
        headers={
            "Origin": "http://evil.example",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert preflight.headers.get("access-control-allow-origin") != "*"


def test_http_cors_listed_origin_reflects_only_matching(auth_config):
    """Listed origin is reflected; foreign Origin is not."""
    allowed = "http://ui.example"
    client = TestClient(
        create_app(
            auth_config,
            _DummyDatabase(),
            cors_allow_origins=[allowed],
        ),
    )
    match = client.get("/docs", headers={"Origin": allowed})
    assert match.headers.get("access-control-allow-origin") == allowed

    foreign = client.get(
        "/docs",
        headers={"Origin": "http://other.example"},
    )
    assert foreign.headers.get("access-control-allow-origin") != allowed
    assert foreign.headers.get("access-control-allow-origin") != "*"