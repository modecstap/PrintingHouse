"""Chroma catalog routes with a fake catalog."""

from __future__ import annotations

from backend.new_core.chroma import Chroma
from backend.new_core.values.percent import Percent
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeChromaCatalog,
    value_catalog_http_client,
)

__all__ = [
    "test_chroma_require_token",
    "test_list_chroma_returns_field_dtos",
    "test_create_chroma_204_records_value",
    "test_delete_chroma_204_records_value",
    "test_should_not_serve_id_routes",
]


def _client_with_fake(fake: FakeChromaCatalog | None = None):
    catalog = fake if fake is not None else FakeChromaCatalog()
    return value_catalog_http_client(catalog, dependencies.get_chroma_catalog)


def test_chroma_require_token() -> None:
    """GET /api/chroma without a token returns 401."""
    with _client_with_fake() as (client, _):
        assert client.get("/api/chroma").status_code == 401


def test_list_chroma_returns_field_dtos() -> None:
    """GET /api/chroma maps catalog rows to JSON without an id."""
    rows = (
        Chroma(
            "4+0",
            Percent(100),
            Percent(100),
            Percent(100),
            Percent(100),
        ),
    )
    fake = FakeChromaCatalog(rows=rows)
    with _client_with_fake(fake) as (client, headers):
        response = client.get("/api/chroma", headers=headers)
        assert response.status_code == 200
        assert response.json() == [
            {
                "name": "4+0",
                "cyan": 100,
                "magenta": 100,
                "yellow": 100,
                "black": 100,
            },
        ]
        assert fake.calls == ["list"]


def test_create_chroma_204_records_value() -> None:
    """POST /api/chroma returns 204 and records the chroma value."""
    fake = FakeChromaCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/chroma",
            headers=headers,
            json={
                "name": "4+0",
                "cyan": 100,
                "magenta": 100,
                "yellow": 100,
                "black": 100,
            },
        )
        assert response.status_code == 204
        assert response.content == b""
        assert fake.last_create == Chroma(
            "4+0",
            Percent(100),
            Percent(100),
            Percent(100),
            Percent(100),
        )


def test_delete_chroma_204_records_value() -> None:
    """DELETE /api/chroma removes the row matching the body."""
    fake = FakeChromaCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.request(
            "DELETE",
            "/api/chroma",
            headers=headers,
            json={
                "name": "4+0",
                "cyan": 100,
                "magenta": 100,
                "yellow": 100,
                "black": 100,
            },
        )
        assert response.status_code == 204
        assert fake.last_delete == Chroma(
            "4+0",
            Percent(100),
            Percent(100),
            Percent(100),
            Percent(100),
        )


def test_should_not_serve_id_routes() -> None:
    """GET, PUT, and DELETE of /api/chroma/{id} are not served."""
    with _client_with_fake() as (client, headers):
        assert client.get("/api/chroma/1", headers=headers).status_code == 404
        assert client.put("/api/chroma/1", headers=headers, json={}).status_code == 404
        assert client.delete("/api/chroma/1", headers=headers).status_code == 404
