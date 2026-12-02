"""Parametrized OrderRepository protocol contracts."""

from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from backend.new_core.order.order import OrderID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.values.percent import Percent
from backend.storage.order.repository import SqlOrderRepository
from backend.test.new_core.in_memory_repositories import InMemoryOrderRepository
from backend.test.repository_contracts.entity_cases import BackendKind
from backend.test.repository_contracts.order_seed import (
    build_contract_order,
    persist_ctx_catalogs,
)
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, content_from_run, make_order

_BACKENDS: tuple[BackendKind, ...] = ("in_memory", "sql")

_ORDER_PARAMS = [
    pytest.param(kind, id=kind)
    for kind in _BACKENDS
]


@pytest.fixture(params=_ORDER_PARAMS)
def order_repo(
    request: pytest.FixtureRequest,
) -> tuple[object, BackendKind]:
    """Opens a fresh order repository for one backend kind.

    :param request: pytest request carrying the parametrized backend kind.

    :return: repository instance and backend kind.
    """
    kind: BackendKind = request.param
    if kind == "in_memory":
        return InMemoryOrderRepository(), kind
    session: Session = request.getfixturevalue("db_session")
    repo = CommitAfterMutation(SqlOrderRepository(session), session)
    return repo, kind


def _save_with_catalogs(
    repo: object,
    kind: BackendKind,
    request: pytest.FixtureRequest,
    order_id: int,
    *,
    count: int = 1,
    description: str = "",
    seed_sql_catalogs: bool = True,
):
    order, ctx = build_contract_order(order_id, count=count, description=description)
    if kind == "sql" and seed_sql_catalogs:
        session: Session = request.getfixturevalue("db_session")
        persist_ctx_catalogs(session, ctx)
    repo.save(order)  # type: ignore[attr-defined]
    return order


def test_next_id_on_empty_store_starts_at_zero_and_advances(
    order_repo: tuple[object, BackendKind],
) -> None:
    """``next_id`` on an empty store returns ``OrderID(0)`` then ``OrderID(1)`` without saves.

    :param order_repo: the repository and backend under test.
    """
    repo, _ = order_repo
    assert repo.next_id() == OrderID(0)  # type: ignore[attr-defined]
    assert repo.next_id() == OrderID(1)  # type: ignore[attr-defined]


def test_save_then_take_round_trips_full_order(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``save`` then ``take`` reloads the full order graph with ``parts_markup``.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    order = _save_with_catalogs(repo, kind, request, 5, count=4, description="полный граф")
    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert loaded == order


def test_save_then_take_round_trips_binding_markup(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``binding_markup`` survives ``save`` and ``take``."""
    repo, kind = order_repo
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(
        20,
        content_from_run(run, spec, count=2, binding_markup=Percent(25)),
    )
    if kind == "sql":
        session: Session = request.getfixturevalue("db_session")
        persist_ctx_catalogs(session, ctx)
    repo.save(order)  # type: ignore[attr-defined]
    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert loaded.product.binding_markup == Percent(25)


def test_duplicate_save_raises_order_id_occupied(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """A second ``save`` of the same id raises ``OrderIdOccupied``.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    order = _save_with_catalogs(repo, kind, request, 7)
    with pytest.raises(OrderIdOccupied):
        repo.save(order)  # type: ignore[attr-defined]


def test_take_missing_raises_order_not_found(
    order_repo: tuple[object, BackendKind],
) -> None:
    """``take`` of a missing id raises ``OrderNotFound``.

    :param order_repo: the repository and backend under test.
    """
    repo, _ = order_repo
    with pytest.raises(OrderNotFound):
        repo.take(OrderID(99))  # type: ignore[attr-defined]


def test_delete_missing_raises_order_not_found(
    order_repo: tuple[object, BackendKind],
) -> None:
    """``delete`` of a missing id raises ``OrderNotFound``.

    :param order_repo: the repository and backend under test.
    """
    repo, _ = order_repo
    with pytest.raises(OrderNotFound):
        repo.delete(OrderID(88))  # type: ignore[attr-defined]


def test_replace_missing_raises_order_not_found(
    order_repo: tuple[object, BackendKind],
) -> None:
    """``replace`` when the id is absent raises ``OrderNotFound``.

    :param order_repo: the repository and backend under test.
    """
    repo, _ = order_repo
    order, _ = build_contract_order(11)
    with pytest.raises(OrderNotFound):
        repo.replace(order)  # type: ignore[attr-defined]


def test_replace_updates_description_and_count_keeps_created_at(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``replace`` changes count and description but keeps the original ``created_at``.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    order = _save_with_catalogs(
        repo,
        kind,
        request,
        12,
        count=2,
        description="до",
    )
    assert order.created_at == TEST_ORDER_CREATED_AT
    run, _, _, _, _, spec = build_worked_run()
    replaced = make_order(
        12,
        content_from_run(
            run,
            spec,
            count=5,
            description="после",
            parts_markup=Percent(17),
        ),
        created_at=order.created_at,
    )
    repo.replace(replaced)  # type: ignore[attr-defined]
    loaded = repo.take(OrderID(12))  # type: ignore[attr-defined]
    assert loaded == replaced


def test_take_latest_orders_by_descending_id(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``take_latest`` returns highest ids first; limit zero yields an empty tuple.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    _save_with_catalogs(repo, kind, request, 1, count=1)
    _save_with_catalogs(
        repo,
        kind,
        request,
        10,
        count=2,
        seed_sql_catalogs=False,
    )
    latest = repo.take_latest(2)  # type: ignore[attr-defined]
    assert [item.id.value for item in latest] == [10, 1]
    assert repo.take_latest(0) == ()  # type: ignore[attr-defined]


def test_delete_then_take_raises_order_not_found(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """After ``delete``, ``take`` raises ``OrderNotFound``.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    order = _save_with_catalogs(repo, kind, request, 40)
    repo.delete(order.id)  # type: ignore[attr-defined]
    with pytest.raises(OrderNotFound):
        repo.take(order.id)  # type: ignore[attr-defined]