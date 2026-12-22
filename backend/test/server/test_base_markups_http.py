"""Base-markups routes with a fake :class:`BaseMarkupService`."""

from __future__ import annotations

from dataclasses import dataclass, field

import pytest
from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.roles import ENGINEER, SALES_MANAGER
from backend.auth.tokens import create_access_token
from backend.new_core.base_markup import DEFAULT_BASE_MARKUPS, BaseMarkups
from backend.new_core.values.percent import Percent
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase


__all__ = [
    "test_base_markups_without_token_401",
    "test_get_returns_default_eighty_triple",
    "test_put_records_body_and_204_empty",
    "test_get_after_save_returns_stored_ints",
    "test_put_invalid_body_422_does_not_save",
    "test_get_ok_for_sales_manager_and_engineer",
    "test_put_ok_for_engineer",
    "test_put_sales_manager_403_does_not_save",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)
_DEFAULT_JSON = {
    "parts_markup": 80,
    "binding_markup": 80,
    "additional_work_markup": 80,
}


@dataclass
class _FakeBaseMarkupService:
    """Fake BaseMarkupService for HTTP tests."""

    stored: BaseMarkups | None = None
    save_calls: list[BaseMarkups] = field(default_factory=list)

    def load(self) -> BaseMarkups:
        """Returns stored triple or the built-in default.

        :return: the ``BaseMarkups`` result.
        """
        if self.stored is not None:
            return self.stored
        return DEFAULT_BASE_MARKUPS

    def save(self, markups: BaseMarkups) -> None:
        """Records a save and stores the triple.

        :param markups: the values to persist.
        """
        self.save_calls.append(markups)
        self.stored = markups


def _client_with_fake(
    fake: _FakeBaseMarkupService,
    role: str = ENGINEER,
) -> tuple[TestClient, dict[str, str]]:
    """Build a test app with a fake service and bearer auth.

    :param fake: service instance injected into the route.
    :param role: role assigned to user ``tester``.

    :return: test client and authorization headers.
    """
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), role)
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_base_markup_service] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_base_markups_without_token_401() -> None:
    """GET and PUT without a token return 401."""
    fake = _FakeBaseMarkupService()
    client, _ = _client_with_fake(fake)
    assert client.get("/api/base-markups").status_code == 401
    assert client.put("/api/base-markups", json=_DEFAULT_JSON).status_code == 401


def test_get_returns_default_eighty_triple() -> None:
    """GET on an empty store returns 80/80/80."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake)
    response = client.get("/api/base-markups", headers=headers)
    assert response.status_code == 200
    assert response.json() == _DEFAULT_JSON
    assert fake.save_calls == []


def test_put_records_body_and_204_empty() -> None:
    """PUT persists the body and responds with an empty 204."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake)
    body = {
        "parts_markup": 10,
        "binding_markup": 20,
        "additional_work_markup": 30,
    }
    response = client.put("/api/base-markups", headers=headers, json=body)
    assert response.status_code == 204
    assert response.content == b""
    assert len(fake.save_calls) == 1
    saved = fake.save_calls[0]
    assert saved.parts.value == 10
    assert saved.binding.value == 20
    assert saved.additional_work.value == 30


def test_get_after_save_returns_stored_ints() -> None:
    """GET after save returns the integers that were stored."""
    stored = BaseMarkups(Percent(5), Percent(-1), Percent(0))
    fake = _FakeBaseMarkupService(stored=stored)
    client, headers = _client_with_fake(fake)
    assert client.get("/api/base-markups", headers=headers).json() == {
        "parts_markup": 5,
        "binding_markup": -1,
        "additional_work_markup": 0,
    }


@pytest.mark.parametrize(
    "payload",
    [
        {
            "parts_markup": 1.5,
            "binding_markup": 2,
            "additional_work_markup": 3,
        },
        {"parts_markup": 1, "binding_markup": 2},
    ],
)
def test_put_invalid_body_422_does_not_save(payload: dict[str, object]) -> None:
    """PUT with a float or a missing field returns 422 and does not save."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake)
    response = client.put("/api/base-markups", headers=headers, json=payload)
    assert response.status_code == 422
    assert fake.save_calls == []


@pytest.mark.parametrize("role", [SALES_MANAGER, ENGINEER])
def test_get_ok_for_sales_manager_and_engineer(role: str) -> None:
    """Sales-manager and engineer can GET the triple."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake, role)
    assert client.get("/api/base-markups", headers=headers).status_code == 200


def test_put_ok_for_engineer() -> None:
    """Engineer can PUT and read back the stored triple."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake, ENGINEER)
    response = client.put(
        "/api/base-markups",
        headers=headers,
        json={"parts_markup": 11, "binding_markup": 22, "additional_work_markup": 33},
    )
    assert response.status_code == 204
    assert client.get("/api/base-markups", headers=headers).json() == {
        "parts_markup": 11,
        "binding_markup": 22,
        "additional_work_markup": 33,
    }


def test_put_sales_manager_403_does_not_save() -> None:
    """Sales-manager cannot PUT markups."""
    fake = _FakeBaseMarkupService()
    client, headers = _client_with_fake(fake, SALES_MANAGER)
    response = client.put(
        "/api/base-markups",
        headers=headers,
        json={"parts_markup": 11, "binding_markup": 22, "additional_work_markup": 33},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Недостаточно прав"
    assert fake.save_calls == []