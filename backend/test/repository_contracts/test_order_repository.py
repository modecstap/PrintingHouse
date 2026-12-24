"""Parametrized OrderRepository protocol contracts."""

from __future__ import annotations

from dataclasses import replace

import pytest
from sqlalchemy.orm import Session

from backend.new_core.operations.cut.cut import Cut
from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.values.percent import Percent
from backend.storage.equipment.cutter import SqlCutterRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterRepository,
    InMemoryOrderRepository,
)
from backend.test.repository_contracts.entity_cases import BackendKind
from backend.test.repository_contracts.order_seed import (
    build_contract_order,
    build_order_with_staple_binding,
    build_pages_without_print_runs,
    persist_ctx_catalogs,
    persist_staple_binding_catalogs,
)
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.new_core.test_print_run import build_worked_run, print_run_factory
from backend.test.storage.helpers import (
    TEST_ORDER_CREATED_AT,
    assert_order_persisted_equal,
    content_from_run,
    make_order,
)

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
    request: pytest.FixtureRequest,
) -> None:
    """Peek ``next_id`` repeats until a save; then the peek advances.

    :param order_repo: the repository and backend under test.
    :param request: pytest request for SQL catalog seeding.
    """
    repo, kind = order_repo
    assert repo.next_id() == OrderID(0)  # type: ignore[attr-defined]
    assert repo.next_id() == OrderID(0)  # type: ignore[attr-defined]
    order = _save_with_catalogs(repo, kind, request, 0)
    assert repo.next_id() == OrderID(1)  # type: ignore[attr-defined]
    assert order.id == OrderID(0)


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
    assert_order_persisted_equal(loaded, order)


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
        sheets=ctx.sheets,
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
    run, _, _, _, ctx, spec = build_worked_run()
    replaced = make_order(
        12,
        content_from_run(
            run,
            spec,
            count=5,
            description="после",
            parts_markup=Percent(17),
        ),
        sheets=ctx.sheets,
        created_at=order.created_at,
    )
    repo.replace(replaced)  # type: ignore[attr-defined]
    loaded = repo.take(OrderID(12))  # type: ignore[attr-defined]
    assert_order_persisted_equal(loaded, replaced)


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


def _cut_times(run: object) -> int:
    operations = run.operations  # type: ignore[attr-defined]
    for operation, times in operations.items():
        if isinstance(operation, Cut):
            return times
    raise AssertionError("cut operation missing")


def test_next_print_run_id_continues_after_save_and_take(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """After ``save``/``take``, assembly uses the stored next print-run id."""
    repo, kind = order_repo
    order = _save_with_catalogs(repo, kind, request, 21, count=1)
    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert loaded.next_print_run_id == 1
    run, _, _, _, ctx, spec = build_worked_run()
    content = content_from_run(run, spec, count=1)
    runs, next_id = print_run_factory(ctx).assemble_print_runs(
        loaded.product,
        loaded.count,
        content.productions,
        starting_run_id=loaded.next_print_run_id,
    )
    assert runs[0].id == PrintRunID(1)
    assert next_id == 2
    assert loaded.id == order.id


def test_save_pages_without_print_runs_does_not_synthesize_runs(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """Product pages without runs round-trip with an empty ``print_runs`` tuple.

    SQL ``take`` rebuilds via ``OrderFactory.rehydrate``, which marks the order
    corrupt when run count mismatches product pages. In-memory returns the saved
    aggregate, so ``is_corrupt`` stays false there.
    """
    repo, kind = order_repo
    order, ctx = build_pages_without_print_runs(22)
    if kind == "sql":
        session: Session = request.getfixturevalue("db_session")
        persist_ctx_catalogs(session, ctx)
    repo.save(order)  # type: ignore[attr-defined]
    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert not loaded.print_runs
    assert_order_persisted_equal(
        loaded,
        order,
        expected_is_corrupt=kind == "sql",
    )


def test_staple_binding_round_trips(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``StapleBinding`` on the product survives ``save`` and ``take``."""
    repo, kind = order_repo
    order, ctx = build_order_with_staple_binding(23)
    if kind == "sql":
        session: Session = request.getfixturevalue("db_session")
        persist_ctx_catalogs(session, ctx)
        persist_staple_binding_catalogs(session)
    repo.save(order)  # type: ignore[attr-defined]
    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert loaded.product.binding == order.product.binding
    assert_order_persisted_equal(loaded, order)


def test_reload_keeps_stored_cut_times_after_cutter_max_stack_change(
    order_repo: tuple[object, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """Changing ``Cutter.max_stack`` in the catalog does not reload cut counts."""
    repo, kind = order_repo
    _, _, _, cut, ctx, _ = build_worked_run()
    order = _save_with_catalogs(repo, kind, request, 24)
    before = _cut_times(order.print_runs[0])
    cutter = ctx.cutters[cut.cutter_id]
    updated_cutter = replace(cutter, max_stack=5)

    if kind == "sql":
        session: Session = request.getfixturevalue("db_session")
        cutter_repo = CommitAfterMutation(SqlCutterRepository(session), session)
        cutter_repo.replace(updated_cutter)
    else:
        cutter_repo = InMemoryCutterRepository(items=dict(ctx.cutters))
        cutter_repo.replace(updated_cutter)

    loaded = repo.take(order.id)  # type: ignore[attr-defined]
    assert _cut_times(loaded.print_runs[0]) == before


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