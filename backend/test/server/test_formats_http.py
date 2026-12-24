"""Format catalog routes with a fake catalog."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeFormatCatalog,
    value_catalog_http_client,
)

__all__ = [
    "test_formats_require_token",
    "test_list_formats_returns_dtos",
    "test_create_format_204_returns_empty_body",
    "test_delete_format_204_calls_catalog",
]


def _client_with_fake(fake: FakeFormatCatalog | None = None):
    catalog = fake if fake is not None else FakeFormatCatalog()
    return value_catalog_http_client(catalog, dependencies.get_format_catalog)


def test_formats_require_token() -> None:
    """GET /api/formats without a token returns 401."""
    with _client_with_fake() as (client, _):
        assert client.get("/api/formats").status_code == 401


def test_list_formats_returns_dtos() -> None:
    """GET /api/formats maps catalog rows to JSON."""
    rows = (Format("A4", 297, 210), Format("B5", 250, 176))
    fake = FakeFormatCatalog(rows=rows)
    with _client_with_fake(fake) as (client, headers):
        response = client.get("/api/formats", headers=headers)
        assert response.status_code == 200
        assert response.json() == [
            {"name": "A4", "height": 297, "width": 210},
            {"name": "B5", "height": 250, "width": 176},
        ]
        assert fake.calls == ["list"]


def test_create_format_204_returns_empty_body() -> None:
    """POST /api/formats returns 204 with an empty body."""
    fake = FakeFormatCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/formats",
            headers=headers,
            json={"name": "SRA3", "height": 450, "width": 320},
        )
        assert response.status_code == 204
        assert response.content == b""
        assert fake.last_create == Format("SRA3", 450, 320)


def test_delete_format_204_calls_catalog() -> None:
    """DELETE /api/formats removes the row matching the body triple."""
    fake = FakeFormatCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.request(
            "DELETE",
            "/api/formats",
            headers=headers,
            json={"name": "A4", "height": 297, "width": 210},
        )
        assert response.status_code == 204
        assert fake.last_delete == Format("A4", 297, 210)
