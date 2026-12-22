"""Role-based access matrix for representative protected routes."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.roles import ENGINEER, SALES_MANAGER, UNASSIGNED
from backend.auth.tokens import create_access_token
from backend.new_core.base_markup import DEFAULT_BASE_MARKUPS
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.catalog_http import FakePrinterCatalog
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "test_orders_list_access_by_role",
    "test_base_markups_access_by_role",
    "test_references_access_by_role",
    "test_equipment_printers_access_by_role",
    "test_api_unknown_role_403",
    "test_api_missing_user_unknown_role_403",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)
_INSUFFICIENT = "Недостаточно прав"
_UNKNOWN_ROLE = "Неизвестная роль пользователя"
_MARKUP_BODY = {
    "parts_markup": 1,
    "binding_markup": 2,
    "additional_work_markup": 3,
}


@dataclass
class _FakeOrderService:
    """Order service that only supports list for access tests."""

    calls: list[str] = field(default_factory=list)

    def get_orders(self, limit: int):
        self.calls.append(f"list:{limit}")
        return ()


@dataclass
class _FakeBaseMarkupService:
    """Base markup service for access tests."""

    save_calls: list[object] = field(default_factory=list)

    def load(self):
        return DEFAULT_BASE_MARKUPS

    def save(self, markups) -> None:
        self.save_calls.append(markups)


@dataclass
class _FakeReferenceService:
    """Reference service for access tests."""

    calls: list[str] = field(default_factory=list)

    def references(self):
        self.calls.append("list")
        return ()

    def reference_orders(self):
        self.calls.append("orders")
        return ()

    def save(self, reference) -> None:
        self.calls.append(f"save:{reference.name}")


def _client(
    role: str,
    extra_overrides: dict[Any, Callable[[], Any]] | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Test app with user ``tester`` assigned ``role`` and optional service fakes.

    :param role: stored role for the bearer user.
    :param extra_overrides: additional FastAPI dependency overrides.

    :return: test client and authorization headers.
    """
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), role)
    app = create_app(_AUTH, _DummyDatabase())
    if extra_overrides:
        for key, factory in extra_overrides.items():
            app.dependency_overrides[key] = factory
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def _assert_forbidden(response) -> None:
    assert response.status_code == 403
    assert response.json()["detail"] == _INSUFFICIENT
    assert "WWW-Authenticate" not in response.headers


@dataclass(frozen=True)
class _RoleExpectation:
    unassigned: int
    sales_manager: int
    engineer: int


_ORDERS_LIST = _RoleExpectation(403, 200, 200)
_MARKUP_GET = _RoleExpectation(403, 200, 200)
_MARKUP_PUT = _RoleExpectation(403, 403, 204)
_REF_LIST = _RoleExpectation(403, 200, 200)
_REF_ORDERS = _RoleExpectation(403, 403, 200)
_REF_POST = _RoleExpectation(403, 403, 204)
_PRINTER_GET = _RoleExpectation(403, 200, 200)
_PRINTER_POST = _RoleExpectation(403, 403, 200)


def _check_status(response, expected: int) -> None:
    if expected == 403:
        _assert_forbidden(response)
    else:
        assert response.status_code == expected


def test_orders_list_access_by_role() -> None:
    """GET /api/orders respects the role matrix."""
    fake = _FakeOrderService()
    overrides = {dependencies.get_order_service: lambda: fake}
    for role, expected in (
        (UNASSIGNED, _ORDERS_LIST.unassigned),
        (SALES_MANAGER, _ORDERS_LIST.sales_manager),
        (ENGINEER, _ORDERS_LIST.engineer),
    ):
        client, headers = _client(role, overrides)
        response = client.get("/api/orders", headers=headers)
        _check_status(response, expected)
        if expected == 200:
            assert fake.calls


def test_base_markups_access_by_role() -> None:
    """GET and PUT /api/base-markups respect the role matrix."""
    fake = _FakeBaseMarkupService()
    overrides = {dependencies.get_base_markup_service: lambda: fake}
    for role, expected_get in (
        (UNASSIGNED, _MARKUP_GET.unassigned),
        (SALES_MANAGER, _MARKUP_GET.sales_manager),
        (ENGINEER, _MARKUP_GET.engineer),
    ):
        client, headers = _client(role, overrides)
        _check_status(client.get("/api/base-markups", headers=headers), expected_get)

    put_expectations = (
        (UNASSIGNED, _MARKUP_PUT.unassigned),
        (SALES_MANAGER, _MARKUP_PUT.sales_manager),
        (ENGINEER, _MARKUP_PUT.engineer),
    )
    for role, expected_put in put_expectations:
        markup_fake = _FakeBaseMarkupService()
        client, headers = _client(
            role,
            {dependencies.get_base_markup_service: lambda: markup_fake},
        )
        response = client.put(
            "/api/base-markups",
            headers=headers,
            json=_MARKUP_BODY,
        )
        _check_status(response, expected_put)
        if expected_put == 204:
            assert markup_fake.save_calls
        else:
            assert markup_fake.save_calls == []


def test_references_access_by_role() -> None:
    """Reference routes respect the role matrix."""
    ref_body = {"name": "n", "description": "d", "order_id": 1}
    list_cases = (
        (UNASSIGNED, _REF_LIST.unassigned),
        (SALES_MANAGER, _REF_LIST.sales_manager),
        (ENGINEER, _REF_LIST.engineer),
    )
    for role, expected in list_cases:
        fake = _FakeReferenceService()
        client, headers = _client(
            role,
            {dependencies.get_reference_service: lambda: fake},
        )
        _check_status(client.get("/api/references", headers=headers), expected)

    orders_cases = (
        (UNASSIGNED, _REF_ORDERS.unassigned),
        (SALES_MANAGER, _REF_ORDERS.sales_manager),
        (ENGINEER, _REF_ORDERS.engineer),
    )
    for role, expected in orders_cases:
        fake = _FakeReferenceService()
        client, headers = _client(
            role,
            {dependencies.get_reference_service: lambda: fake},
        )
        _check_status(
            client.get("/api/references/orders", headers=headers),
            expected,
        )

    post_cases = (
        (UNASSIGNED, _REF_POST.unassigned),
        (SALES_MANAGER, _REF_POST.sales_manager),
        (ENGINEER, _REF_POST.engineer),
    )
    for role, expected in post_cases:
        fake = _FakeReferenceService()
        client, headers = _client(
            role,
            {dependencies.get_reference_service: lambda: fake},
        )
        response = client.post("/api/references", headers=headers, json=ref_body)
        _check_status(response, expected)
        if expected == 204:
            assert fake.calls
        else:
            assert fake.calls == []


def test_equipment_printers_access_by_role() -> None:
    """Equipment printer routes respect the role matrix."""
    printer_fake = FakePrinterCatalog()
    overrides = {dependencies.get_printer_catalog: lambda: printer_fake}
    write_body = {
        "name": "p",
        "startup": "0",
        "cyan": "0",
        "magenta": "0",
        "yellow": "0",
        "black": "0",
    }
    for role, expected in (
        (UNASSIGNED, _PRINTER_GET.unassigned),
        (SALES_MANAGER, _PRINTER_GET.sales_manager),
        (ENGINEER, _PRINTER_GET.engineer),
    ):
        client, headers = _client(role, overrides)
        _check_status(
            client.get("/api/equipment/printers", headers=headers),
            expected,
        )

    for role, expected in (
        (UNASSIGNED, _PRINTER_POST.unassigned),
        (SALES_MANAGER, _PRINTER_POST.sales_manager),
        (ENGINEER, _PRINTER_POST.engineer),
    ):
        client, headers = _client(role, overrides)
        response = client.post(
            "/api/equipment/printers",
            headers=headers,
            json=write_body,
        )
        _check_status(response, expected)


def test_api_unknown_role_403() -> None:
    """Unknown stored role on /api returns unknown-role 403, not insufficient rights."""
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), "bad-role")
    fake = _FakeOrderService()
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_order_service] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    client = TestClient(app)
    response = client.get("/api/orders", headers=headers)
    assert response.status_code == 403
    assert response.json()["detail"] == _UNKNOWN_ROLE
    assert "WWW-Authenticate" not in response.headers


def test_api_missing_user_unknown_role_403() -> None:
    """Missing user is 401; unknown role stays 403 unknown-role on /api."""
    store = InMemoryUserStore()
    store.add("known", hash_password("pass"), "bad-role")
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    app.dependency_overrides[dependencies.get_order_service] = lambda: _FakeOrderService()
    missing_token = create_access_token("ghost", _AUTH)
    with TestClient(app) as client:
        missing = client.get(
            "/api/orders",
            headers={"Authorization": f"Bearer {missing_token}"},
        )
        bad_role = client.get(
            "/api/orders",
            headers={
                "Authorization": f"Bearer {create_access_token('known', _AUTH)}",
            },
        )
    assert missing.status_code == 401
    assert missing.headers.get("WWW-Authenticate") == "Bearer"
    assert bad_role.status_code == 403
    assert bad_role.json()["detail"] == _UNKNOWN_ROLE