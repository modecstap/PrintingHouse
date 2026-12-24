"""Staff catalog routes with a fake :class:`PressOperatorCatalog`."""

from __future__ import annotations

from decimal import Decimal

from backend.new_core.personal.press_operator import PressOperatorID
from backend.new_core.values.money import Money
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakePressOperatorCatalog,
    FakeStapleOperatorCatalog,
    catalog_http_client,
)

__all__ = [
    "test_staff_routes_require_token",
    "test_create_press_operator_returns_id",
    "test_create_staple_operator_returns_id",
    "test_replace_press_operator_204",
    "test_replace_press_operator_404_when_missing",
]


def _client_with_fake(fake: FakePressOperatorCatalog) -> tuple:
    return catalog_http_client(
        {dependencies.get_press_operator_catalog: lambda: fake},
    )


_OPERATOR_JSON = {"id": 5, "name": "Оператор", "salary_by_operation": "100.50"}


_OPERATOR_WRITE_JSON = {"name": "Оператор", "salary_by_operation": "100.50"}


def test_staff_routes_require_token():
    """Handles test staff routes require token.
    """
    fake = FakePressOperatorCatalog()
    with _client_with_fake(fake) as (client, _):
        assert client.get("/api/staff/press-operators").status_code == 401


def test_create_press_operator_returns_id():
    """Handles test create press operator returns id.
    """
    fake = FakePressOperatorCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/staff/press-operators",
            headers=headers,
            json=_OPERATOR_WRITE_JSON,
        )
        assert response.status_code == 200
        assert response.json() == {"id": 3}
        assert fake.calls == ["create_press_operator"]


def test_replace_press_operator_204():
    """Handles test replace press operator 204.
    """
    fake = FakePressOperatorCatalog()
    with _client_with_fake(fake) as (client, headers):
        response = client.put(
            "/api/staff/press-operators/5",
            headers=headers,
            json=_OPERATOR_JSON,
        )
        assert response.status_code == 204
        assert fake.calls == ["replace:5"]
        assert fake.last_replace_press_operator == (
            PressOperatorID(5),
            "Оператор",
            Money(Decimal("100.50")),
        )


def test_replace_press_operator_404_when_missing():
    """Handles test replace press operator 404 when missing.
    """
    fake = FakePressOperatorCatalog(missing_press_operator_ids={9})
    with _client_with_fake(fake) as (client, headers):
        body = dict(_OPERATOR_JSON, id=9)
        response = client.put(
            "/api/staff/press-operators/9",
            headers=headers,
            json=body,
        )
        assert response.status_code == 404


def test_create_staple_operator_returns_id() -> None:
    """POST /api/staff/staple-operators returns the assigned id."""
    fake = FakeStapleOperatorCatalog()
    with catalog_http_client(
        {dependencies.get_staple_operator_catalog: lambda: fake},
    ) as (client, headers):
        response = client.post(
            "/api/staff/staple-operators",
            headers=headers,
            json=_OPERATOR_WRITE_JSON,
        )
        assert response.status_code == 200
        assert response.json() == {"id": 4}
        assert fake.calls == ["create_staple_operator"]
