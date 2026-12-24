"""Order HTTP routes with seeded SQL catalogs and a real OrderService."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.roles import ENGINEER, SALES_MANAGER
from backend.auth.tokens import create_access_token
from backend.storage.chroma import SqlChromaRepository
from backend.storage.edges import SqlEdgesRepository
from backend.storage.format import SqlFormatRepository
from backend.server import dependencies
from backend.server.app import create_app
from backend.server.product import product_to_dto
from backend.storage.database import Database
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.repository_contracts.order_seed import persist_ctx_catalogs
from backend.test.server.conftest import InMemoryUserStore
from backend.test.repository_contracts.order_seed import SEED_CHROMA, SEED_EDGES
from backend.test.storage.helpers import product_from_run
from backend.test.storage.catalog_on_save_support import (
    NEW_CHROMA,
    NEW_EDGES,
    NEW_FORMAT,
    count_matching_chroma,
    count_matching_edges,
    count_matching_formats,
    persist_ctx_without_sheets,
)

__all__ = [
    "test_laminate_without_film_quote_is_422_and_does_not_save",
    "test_laminate_without_film_save_is_422_and_leaves_orders_empty",
    "test_laminate_without_film_replace_is_422_and_leaves_order_unchanged",
    "test_sales_manager_save_adds_uncatalogued_page_values",
    "test_sales_manager_cannot_post_value_catalogs",
    "test_engineer_duplicate_value_catalog_post_returns_409",
    "test_quote_http_does_not_insert_uncatalogued_values",
    "test_failed_http_save_rolls_back_new_format",
]

_AUTH = AuthConfig("unit-test-secret", "HS256", 60)
_LAMINATE_DONT_DETAIL = (
    "print_run: при ламинации «Нет» операции ламинации нет"
)


def _client_with_db(
    ph_database: Database,
    *,
    role: str = ENGINEER,
) -> tuple[TestClient, dict[str, str]]:
    """Test client with real database and bearer auth for user ``tester``.

    :param ph_database: application database handle.
    :param role: stored role for the bearer user.

    :return: test client and authorization headers.
    """
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), role)
    app = create_app(_AUTH, ph_database)
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def _valid_product_payload() -> dict:
    """Quote or save body built from the worked-run product."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    from backend.test.new_core.in_memory_repositories import InMemorySheetRepository

    return {
        "product": product_to_dto(
            prepared.product,
            prepared.productions,
            InMemorySheetRepository(items=dict(ctx.sheets)),
        ).model_dump(mode="json"),
        "count": 2,
    }


def _payload_with_new_catalog_values() -> dict:
    """Worked-run payload whose page uses format, chroma, and edges not yet stored."""
    payload = _valid_product_payload()
    spec = payload["product"]["blocks"][0]["specification"]
    spec["target"] = {
        "name": NEW_FORMAT.name,
        "height": NEW_FORMAT.height,
        "width": NEW_FORMAT.width,
    }
    spec["chroma"] = {
        "name": NEW_CHROMA.name,
        "cyan": NEW_CHROMA.cyan.value,
        "magenta": NEW_CHROMA.magenta.value,
        "yellow": NEW_CHROMA.yellow.value,
        "black": NEW_CHROMA.black.value,
    }
    spec["edges"] = {
        "name": NEW_EDGES.name,
        "bleeds": NEW_EDGES.bleeds,
        "spacing": NEW_EDGES.spacing,
    }
    return payload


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


def test_sales_manager_save_adds_uncatalogued_page_values(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Sales manager save returns 404 when page values are not in the catalog."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    client, headers = _client_with_db(ph_database, role=SALES_MANAGER)

    response = client.post(
        "/api/orders",
        headers=headers,
        json=_payload_with_new_catalog_values(),
    )

    assert response.status_code == 404
    session = ph_database.session_factory()
    try:
        assert NEW_FORMAT not in SqlFormatRepository(session).all()
        assert NEW_CHROMA not in SqlChromaRepository(session).all()
        assert NEW_EDGES not in SqlEdgesRepository(session).all()
    finally:
        session.close()


def test_sales_manager_cannot_post_value_catalogs(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Explicit value-catalog POST routes stay engineer-only for sales managers."""
    persist_ctx_catalogs(db_session, build_worked_run()[4])
    client, headers = _client_with_db(ph_database, role=SALES_MANAGER)
    routes = (
        ("/api/formats", {"name": "x", "height": 1, "width": 2}),
        (
            "/api/chroma",
            {"name": "1+0", "cyan": 100, "magenta": 0, "yellow": 0, "black": 0},
        ),
        ("/api/edges", {"name": "e", "bleeds": 0, "spacing": 0}),
    )
    for path, body in routes:
        assert client.post(path, headers=headers, json=body).status_code == 403


def test_engineer_duplicate_value_catalog_post_returns_409(
    ph_database: Database,
    db_session: Session,
) -> None:
    """Engineer catalog POST still rejects an existing triple with 409."""
    run, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    press = next(iter(ctx.sheets.values())).format
    client, headers = _client_with_db(ph_database, role=ENGINEER)
    duplicates = (
        (
            "/api/formats",
            {"name": press.name, "height": press.height, "width": press.width},
        ),
        (
            "/api/chroma",
            {
                "name": SEED_CHROMA.name,
                "cyan": SEED_CHROMA.cyan.value,
                "magenta": SEED_CHROMA.magenta.value,
                "yellow": SEED_CHROMA.yellow.value,
                "black": SEED_CHROMA.black.value,
            },
        ),
        (
            "/api/edges",
            {
                "name": SEED_EDGES.name,
                "bleeds": SEED_EDGES.bleeds,
                "spacing": SEED_EDGES.spacing,
            },
        ),
    )
    for path, body in duplicates:
        assert client.post(path, headers=headers, json=body).status_code == 409


def test_quote_http_does_not_insert_uncatalogued_values(
    ph_database: Database,
    db_session: Session,
) -> None:
    """HTTP quote succeeds without adding uncatalogued page values."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    client, headers = _client_with_db(ph_database)
    session = ph_database.session_factory()
    try:
        formats_before = SqlFormatRepository(session).all()
        chroma_before = SqlChromaRepository(session).all()
        edges_before = SqlEdgesRepository(session).all()
    finally:
        session.close()

    response = client.post(
        "/api/orders/quote",
        headers=headers,
        json=_payload_with_new_catalog_values(),
    )

    assert response.status_code == 200
    session = ph_database.session_factory()
    try:
        assert SqlFormatRepository(session).all() == formats_before
        assert SqlChromaRepository(session).all() == chroma_before
        assert SqlEdgesRepository(session).all() == edges_before
    finally:
        session.close()


def test_failed_http_save_rolls_back_new_format(
    ph_database: Database,
    db_session: Session,
) -> None:
    """A failed order POST rolls back a format row from find_or_add."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_without_sheets(db_session, ctx)
    store = InMemoryUserStore()
    store.add("tester", hash_password("pass"), ENGINEER)
    app = create_app(_AUTH, ph_database)
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    client = TestClient(app, raise_server_exceptions=False)
    payload = _payload_with_new_catalog_values()

    response = client.post("/api/orders", headers=headers, json=payload)

    assert response.status_code == 404
    verify = ph_database.session_factory()
    try:
        assert client.get("/api/orders", headers=headers).json() == []
        assert count_matching_formats(verify, NEW_FORMAT) == 0
        assert count_matching_chroma(verify, NEW_CHROMA) == 0
        assert count_matching_edges(verify, NEW_EDGES) == 0
    finally:
        verify.close()