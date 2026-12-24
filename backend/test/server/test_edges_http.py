"""Edges catalog routes with a fake catalog."""

from __future__ import annotations

from backend.new_core.edges import Edges
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeEdgesCatalog,
    value_catalog_http_client,
)

__all__ = [
    "test_edges_require_token",
    "test_list_edges_returns_field_dtos",
    "test_create_edges_204_records_value",
    "test_delete_edges_204_records_value",
    "test_should_not_serve_id_routes",
]


def _client_with_fake(fake: FakeEdgesCatalog | None = None):
    catalog = fake if fake is not None else FakeEdgesCatalog()
    return value_catalog_http_client(catalog, dependencies.get_edges_catalog)


def test_edges_require_token() -> None:
    """GET /api/edges without a token returns 401."""
    with _client_with_fake() as (client, _):
        assert client.get("/api/edges").status_code == 401


def test_list_edges_returns_field_dtos() -> None:
    """GET /api/edges maps catalog rows to JSON without an id."""
    rows = (Edges("std", 2, 5),)
    fake = FakeEdgesCatalog(rows=rows)
    with _client_with_fake(fake) as (client, headers):
        response = client.get("/api/edges", headers=headers)
        assert response.status_code == 200
        assert response.json() == [{"name": "std", "bleeds": 2, "spacing": 5}]
        assert fake.calls == ["list"]


def test_create_edges_204_records_value() -> None:
    """POST /api/edges returns 204 and records the edges value."""
    fake = FakeEdgesCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/edges",
            headers=headers,
            json={"name": "std", "bleeds": 2, "spacing": 5},
        )
        assert response.status_code == 204
        assert response.content == b""
        assert fake.last_create == Edges("std", 2, 5)


def test_delete_edges_204_records_value() -> None:
    """DELETE /api/edges removes the row matching the body."""
    fake = FakeEdgesCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.request(
            "DELETE",
            "/api/edges",
            headers=headers,
            json={"name": "std", "bleeds": 2, "spacing": 5},
        )
        assert response.status_code == 204
        assert fake.last_delete == Edges("std", 2, 5)


def test_should_not_serve_id_routes() -> None:
    """GET, PUT, and DELETE of /api/edges/{id} are not served."""
    with _client_with_fake() as (client, headers):
        assert client.get("/api/edges/1", headers=headers).status_code == 404
        assert client.put("/api/edges/1", headers=headers, json={}).status_code == 404
        assert client.delete("/api/edges/1", headers=headers).status_code == 404
