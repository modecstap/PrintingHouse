"""Coating catalog routes with a fake catalog."""

from __future__ import annotations

from dataclasses import dataclass, field

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.coating.coating import Coating
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_coatings_require_token",
    "test_list_coatings_returns_field_dtos",
    "test_create_coating_204_records_value",
    "test_delete_coating_204_records_value",
    "test_should_not_serve_id_routes",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


@dataclass
class _FakeCoatingCatalog:
    """Fake CoatingCatalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)
    rows: tuple[Coating, ...] = ()
    last_create: Coating | None = None
    last_delete: Coating | None = None

    def coatings(self) -> tuple[Coating, ...]:
        self.calls.append("list")
        return self.rows

    def create_coating(self, coating: Coating) -> None:
        self.calls.append("create")
        self.last_create = coating

    def delete_coating(self, coating: Coating) -> None:
        self.calls.append("delete")
        self.last_delete = coating


def _client_with_fake(
    fake: _FakeCoatingCatalog | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Builds a test client with dependency overrides.

    :param fake: the fake catalog.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    catalog = fake if fake is not None else _FakeCoatingCatalog()
    store = InMemoryUserStore({"tester": hash_password("pass")})
    database = _DummyDatabase()
    app = create_app(_AUTH, database)
    app.dependency_overrides[dependencies.get_coating_catalog] = lambda: catalog
    app.dependency_overrides[dependencies.get_coating_catalog_and_session] = (
        lambda: (catalog, database.session_factory())
    )
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_coatings_require_token() -> None:
    """GET /api/coatings without a token returns 401."""
    client, _ = _client_with_fake()
    assert client.get("/api/coatings").status_code == 401


def test_list_coatings_returns_field_dtos() -> None:
    """GET /api/coatings maps catalog rows to JSON without an id."""
    rows = (Coating("Матовая"),)
    fake = _FakeCoatingCatalog(rows=rows)
    client, headers = _client_with_fake(fake)
    response = client.get("/api/coatings", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"name": "Матовая"}]
    assert fake.calls == ["list"]


def test_create_coating_204_records_value() -> None:
    """POST /api/coatings returns 204 and records the coating value."""
    fake = _FakeCoatingCatalog()
    client, headers = _client_with_fake(fake)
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
    fake = _FakeCoatingCatalog()
    client, headers = _client_with_fake(fake)
    response = client.request(
        "DELETE",
        "/api/coatings",
        headers=headers,
        json={"name": "Матовая"},
    )
    assert response.status_code == 204
    assert fake.last_delete == Coating("Матовая")


def test_should_not_serve_id_routes() -> None:
    """GET, PUT, and DELETE of /api/coatings/{id} are not served."""
    client, headers = _client_with_fake()
    assert client.get("/api/coatings/1", headers=headers).status_code == 404
    assert client.put("/api/coatings/1", headers=headers, json={}).status_code == 404
    assert client.delete("/api/coatings/1", headers=headers).status_code == 404