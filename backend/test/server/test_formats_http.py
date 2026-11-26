"""Format catalog routes with a fake catalog."""

from __future__ import annotations

from dataclasses import dataclass, field

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.format import Format
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_formats_require_token",
    "test_list_formats_returns_dtos",
    "test_create_format_200_returns_assigned_id",
    "test_delete_format_204_calls_catalog",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


@dataclass
class _FakeFormatCatalog:
    """Fake FormatCatalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)
    rows: tuple[Format, ...] = ()
    created_format_id: int = 5
    last_create: Format | None = None
    last_delete: Format | None = None

    def formats(self) -> tuple[Format, ...]:
        self.calls.append("list")
        return self.rows

    def create_format(self, format: Format) -> int:
        self.calls.append("create")
        self.last_create = format
        return self.created_format_id

    def delete_format(self, format: Format) -> None:
        self.calls.append("delete")
        self.last_delete = format


def _client_with_fake(
    fake: _FakeFormatCatalog | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Builds a test client with dependency overrides.

    :param fake: the fake catalog.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    catalog = fake if fake is not None else _FakeFormatCatalog()
    store = InMemoryUserStore({"tester": hash_password("pass")})
    database = _DummyDatabase()
    app = create_app(_AUTH, database)
    app.dependency_overrides[dependencies.get_format_catalog] = lambda: catalog
    app.dependency_overrides[dependencies.get_format_catalog_and_session] = (
        lambda: (catalog, database.session_factory())
    )
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_formats_require_token() -> None:
    """GET /api/formats without a token returns 401."""
    client, _ = _client_with_fake()
    assert client.get("/api/formats").status_code == 401


def test_list_formats_returns_dtos() -> None:
    """GET /api/formats maps catalog rows to JSON."""
    rows = (Format("A4", 297, 210), Format("", 100, 200))
    fake = _FakeFormatCatalog(rows=rows)
    client, headers = _client_with_fake(fake)
    response = client.get("/api/formats", headers=headers)
    assert response.status_code == 200
    assert response.json() == [
        {"name": "A4", "height": 297, "width": 210},
        {"name": "", "height": 100, "width": 200},
    ]
    assert fake.calls == ["list"]


def test_create_format_200_returns_assigned_id() -> None:
    """POST /api/formats returns the id from the catalog service."""
    fake = _FakeFormatCatalog(created_format_id=9)
    client, headers = _client_with_fake(fake)
    response = client.post(
        "/api/formats",
        headers=headers,
        json={"name": "SRA3", "height": 450, "width": 320},
    )
    assert response.status_code == 200
    assert response.json() == {"id": 9}
    assert fake.last_create == Format("SRA3", 450, 320)


def test_delete_format_204_calls_catalog() -> None:
    """DELETE /api/formats removes the row matching the body triple."""
    fake = _FakeFormatCatalog()
    client, headers = _client_with_fake(fake)
    response = client.request(
        "DELETE",
        "/api/formats",
        headers=headers,
        json={"name": "A4", "height": 297, "width": 210},
    )
    assert response.status_code == 204
    assert fake.last_delete == Format("A4", 297, 210)