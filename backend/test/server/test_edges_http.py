"""Edges catalog routes with a fake catalog."""

from __future__ import annotations

from dataclasses import dataclass, field

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.edges import Edges
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_edges_require_token",
    "test_list_edges_returns_field_dtos",
    "test_create_edges_204_records_value",
    "test_delete_edges_204_records_value",
    "test_should_not_serve_id_routes",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


@dataclass
class _FakeEdgesCatalog:
    """Fake EdgesCatalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)
    rows: tuple[Edges, ...] = ()
    last_create: Edges | None = None
    last_delete: Edges | None = None

    def edges_rows(self) -> tuple[Edges, ...]:
        self.calls.append("list")
        return self.rows

    def create_edges(self, edges: Edges) -> None:
        self.calls.append("create")
        self.last_create = edges

    def delete_edges(self, edges: Edges) -> None:
        self.calls.append("delete")
        self.last_delete = edges


def _client_with_fake(
    fake: _FakeEdgesCatalog | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Builds a test client with dependency overrides.

    :param fake: the fake catalog.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    catalog = fake if fake is not None else _FakeEdgesCatalog()
    store = InMemoryUserStore({"tester": hash_password("pass")})
    database = _DummyDatabase()
    app = create_app(_AUTH, database)
    app.dependency_overrides[dependencies.get_edges_catalog] = lambda: catalog
    app.dependency_overrides[dependencies.get_edges_catalog_and_session] = (
        lambda: (catalog, database.session_factory())
    )
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_edges_require_token() -> None:
    """GET /api/edges without a token returns 401."""
    client, _ = _client_with_fake()
    assert client.get("/api/edges").status_code == 401


def test_list_edges_returns_field_dtos() -> None:
    """GET /api/edges maps catalog rows to JSON without an id."""
    rows = (Edges("std", 2, 5),)
    fake = _FakeEdgesCatalog(rows=rows)
    client, headers = _client_with_fake(fake)
    response = client.get("/api/edges", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"name": "std", "bleeds": 2, "spacing": 5}]
    assert fake.calls == ["list"]


def test_create_edges_204_records_value() -> None:
    """POST /api/edges returns 204 and records the edges value."""
    fake = _FakeEdgesCatalog()
    client, headers = _client_with_fake(fake)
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
    fake = _FakeEdgesCatalog()
    client, headers = _client_with_fake(fake)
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
    client, headers = _client_with_fake()
    assert client.get("/api/edges/1", headers=headers).status_code == 404
    assert client.put("/api/edges/1", headers=headers, json={}).status_code == 404
    assert client.delete("/api/edges/1", headers=headers).status_code == 404