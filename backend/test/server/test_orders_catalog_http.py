"""Order HTTP routes with seeded SQL catalogs and a real OrderService."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.server import dependencies
from backend.server.app import create_app
from backend.server.mapping import product_to_dto
from backend.storage.database import Database
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.repository_contracts.order_seed import persist_ctx_catalogs
from backend.test.server.conftest import InMemoryUserStore
from backend.test.storage.helpers import product_from_run

pytest_plugins = ["backend.test.storage.conftest"]

__all__ = [
    "test_laminate_without_film_quote_is_422_and_does_not_save",
    "test_laminate_without_film_save_is_422_and_leaves_orders_empty",
    "test_laminate_without_film_replace_is_422_and_leaves_order_unchanged",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)
_LAMINATE_DONT_DETAIL = (
    "print_run: при ламинации «Нет» операции ламинации нет"
)


def _client_with_db(
    ph_database: Database,
) -> tuple[TestClient, dict[str, str]]:
    """Test client with real database and bearer auth for user ``tester``.

    :param ph_database: application database handle.

    :return: test client and authorization headers.
    """
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_AUTH, ph_database)
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def _valid_product_payload() -> dict:
    """Quote or save body built from the worked-run product."""
    run, _, _, _, _, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    return {
        "product": product_to_dto(
            prepared.product,
            prepared.productions,
        ).model_dump(mode="json"),
        "count": 2,
    }


def _laminate_without_film_payload() -> dict:
    """Lamination DONT, no film, laminate operation still present."""
    payload = _valid_product_payload()
    block = payload["product"]["blocks"][0]
    block["specification"]["lamination"] = "DONT"
    block["specification"]["film_id"] = None
    assert block.get("laminate") is not None
    return payload


def test_laminate_without_film_quote_is_422_and_does_not_save(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Quote rejects laminate on DONT spec and does not persist an order."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    client, headers = _client_with_db(ph_database)

    response = client.post(
        "/api/orders/quote",
        headers=headers,
        json=_laminate_without_film_payload(),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == _LAMINATE_DONT_DETAIL
    assert client.get("/api/orders", headers=headers).json() == []


def test_laminate_without_film_save_is_422_and_leaves_orders_empty(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Save rejects laminate on DONT spec and leaves the order table empty."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    client, headers = _client_with_db(ph_database)

    response = client.post(
        "/api/orders",
        headers=headers,
        json=_laminate_without_film_payload(),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == _LAMINATE_DONT_DETAIL
    assert client.get("/api/orders", headers=headers).json() == []


def test_laminate_without_film_replace_is_422_and_leaves_order_unchanged(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Replace rejects invalid laminate and keeps the stored order content."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    client, headers = _client_with_db(ph_database)
    save_response = client.post(
        "/api/orders",
        headers=headers,
        json=_valid_product_payload(),
    )
    assert save_response.status_code == 200
    order_id = save_response.json()["id"]
    before = client.get(f"/api/orders/{order_id}", headers=headers).json()

    response = client.put(
        f"/api/orders/{order_id}",
        headers=headers,
        json=_laminate_without_film_payload(),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == _LAMINATE_DONT_DETAIL
    after = client.get(f"/api/orders/{order_id}", headers=headers).json()
    assert after == before