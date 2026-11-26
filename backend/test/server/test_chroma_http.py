"""Chroma catalog routes with a fake catalog."""

from __future__ import annotations

from dataclasses import dataclass, field

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.chroma import Chroma
from backend.new_core.values.percent import Percent
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_chroma_require_token",
    "test_list_chroma_returns_field_dtos",
    "test_create_chroma_204_records_value",
    "test_delete_chroma_204_records_value",
    "test_should_not_serve_id_routes",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


@dataclass
class _FakeChromaCatalog:
    """Fake ChromaCatalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)
    rows: tuple[Chroma, ...] = ()
    last_create: Chroma | None = None
    last_delete: Chroma | None = None

    def chroma_rows(self) -> tuple[Chroma, ...]:
        self.calls.append("list")
        return self.rows

    def create_chroma(self, chroma: Chroma) -> None:
        self.calls.append("create")
        self.last_create = chroma

    def delete_chroma(self, chroma: Chroma) -> None:
        self.calls.append("delete")
        self.last_delete = chroma


def _client_with_fake(
    fake: _FakeChromaCatalog | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Builds a test client with dependency overrides.

    :param fake: the fake catalog.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    catalog = fake if fake is not None else _FakeChromaCatalog()
    store = InMemoryUserStore({"tester": hash_password("pass")})
    database = _DummyDatabase()
    app = create_app(_AUTH, database)
    app.dependency_overrides[dependencies.get_chroma_catalog] = lambda: catalog
    app.dependency_overrides[dependencies.get_chroma_catalog_and_session] = (
        lambda: (catalog, database.session_factory())
    )
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_chroma_require_token() -> None:
    """GET /api/chroma without a token returns 401."""
    client, _ = _client_with_fake()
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
    fake = _FakeChromaCatalog(rows=rows)
    client, headers = _client_with_fake(fake)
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
    fake = _FakeChromaCatalog()
    client, headers = _client_with_fake(fake)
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
    fake = _FakeChromaCatalog()
    client, headers = _client_with_fake(fake)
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
    client, headers = _client_with_fake()
    assert client.get("/api/chroma/1", headers=headers).status_code == 404
    assert client.put("/api/chroma/1", headers=headers, json={}).status_code == 404
    assert client.delete("/api/chroma/1", headers=headers).status_code == 404