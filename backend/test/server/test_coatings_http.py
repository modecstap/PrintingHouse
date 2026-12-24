"""Coating catalog routes with a fake catalog."""

from __future__ import annotations

from backend.new_core.coating.coating import Coating
from backend.new_core.coating.repository import CoatingAlreadyExists, CoatingInUse
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeCoatingCatalog,
    value_catalog_http_client,
)

__all__ = [
    "test_coatings_require_token",
    "test_list_coatings_returns_field_dtos",
    "test_create_coating_204_records_value",
    "test_delete_coating_204_records_value",
    "test_delete_coating_in_use_returns_409",
    "test_create_coating_duplicate_returns_409",
    "test_should_not_serve_id_routes",
]


def _client_with_fake(fake: FakeCoatingCatalog | None = None):
    catalog = fake if fake is not None else FakeCoatingCatalog()
    return value_catalog_http_client(catalog, dependencies.get_coating_catalog)


def test_coatings_require_token() -> None:
    """GET /api/coatings without a token returns 401."""
    with _client_with_fake() as (client, _):
        assert client.get("/api/coatings").status_code == 401


def test_list_coatings_returns_field_dtos() -> None:
    """GET /api/coatings maps catalog rows to JSON without an id."""
    rows = (Coating("Матовая"),)
    fake = FakeCoatingCatalog(rows=rows)
    with _client_with_fake(fake) as (client, headers):
        response = client.get("/api/coatings", headers=headers)
        assert response.status_code == 200
        assert response.json() == [{"name": "Матовая"}]
        assert fake.calls == ["list"]


def test_create_coating_204_records_value() -> None:
    """POST /api/coatings returns 204 and records the coating value."""
    fake = FakeCoatingCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/coatings",
            headers=headers,
            json={"name": "Матовая"},
        )
        assert response.status_code == 204
        assert response.content == b""
        assert fake.last_create == Coating("Матовая")


def test_delete_coating_204_records_value() -> None:
    """DELETE /api/coatings removes the row matching the body."""
    fake = FakeCoatingCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.request(
            "DELETE",
            "/api/coatings",
            headers=headers,
            json={"name": "Матовая"},
        )
        assert response.status_code == 204
        assert fake.last_delete == Coating("Матовая")


def test_delete_coating_in_use_returns_409() -> None:
    """DELETE /api/coatings for a referenced coating returns 409."""
    coating = Coating("Матовая")
    fake = FakeCoatingCatalog(delete_error=CoatingInUse(coating))
    with _client_with_fake(fake) as (client, headers):
        response = client.request(
            "DELETE",
            "/api/coatings",
            headers=headers,
            json={"name": "Матовая"},
        )
        assert response.status_code == 409
        assert response.json() == {
            "detail": "delete: покрытие используется, name=Матовая",
        }


def test_create_coating_duplicate_returns_409() -> None:
    """POST /api/coatings for a duplicate name returns 409."""
    fake = FakeCoatingCatalog(
        create_error=CoatingAlreadyExists(Coating("Матовая")),
    )
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/coatings",
            headers=headers,
            json={"name": "Матовая"},
        )
        assert response.status_code == 409
        assert response.json() == {"detail": "new: покрытие уже есть, name=Матовая"}


def test_should_not_serve_id_routes() -> None:
    """GET, PUT, and DELETE of /api/coatings/{id} are not served."""
    with _client_with_fake() as (client, headers):
        assert client.get("/api/coatings/1", headers=headers).status_code == 404
        assert client.put("/api/coatings/1", headers=headers, json={}).status_code == 404
        assert client.delete("/api/coatings/1", headers=headers).status_code == 404
