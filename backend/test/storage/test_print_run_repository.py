"""Print-run persistence through the order repository."""

import pytest
from sqlalchemy.orm import Session

from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.order.unit_of_work import SqlOrderUnitOfWork
from backend.test.new_core.in_memory_repositories import InMemoryCutterRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import (
    WORKED_PAGE_COUNT,
    assert_print_run_equal,
    content_from_run,
    make_order,
)


__all__ = [
    "test_save_all_then_take_all_preserves_order",
    "test_second_save_all_replaces_runs",
    "test_adopt_after_reload_uses_next_print_run_id",
    "test_rollback_does_not_consume_print_run_id",
]


def test_save_all_then_take_all_preserves_order(db_session: Session):
    """Tuple order and block graph survive a round trip.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(1, content_from_run(run, spec, count=1))

    with db_session.begin():
        repo.save(order)

    loaded = repo.take(OrderID(1))
    assert_print_run_equal(loaded.print_runs[0], order.print_runs[0])
    assert loaded == order


def test_second_save_all_replaces_runs(db_session: Session):
    """Second write replaces prior runs for the order.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(1, content_from_run(run, spec, count=1))

    with db_session.begin():
        repo.save(order)

    updated = make_order(1, content_from_run(run, spec, count=20))
    with db_session.begin():
        repo.replace(updated)

    loaded = repo.take(OrderID(1))
    assert loaded.print_runs[0].page_needed == 20 * WORKED_PAGE_COUNT


def test_adopt_after_reload_uses_next_print_run_id(db_session: Session):
    """Reload keeps the counter, so the next adopt does not reuse id 0.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    content = content_from_run(run, spec, count=1)
    order = make_order(1, content)

    with db_session.begin():
        repo.save(order)

    with db_session.begin():
        loaded = repo.take(OrderID(1))
        extra_runs = PrintRunFactory(
            InMemoryCutterRepository(items=dict(ctx.cutters)),
        ).assemble_print_runs(
            loaded,
            content.productions,
            allocate_print_run_id=loaded.allocate_print_run_id,
        )
        loaded.adopt_print_runs(extra_runs)
        assert loaded.print_runs[0].id == PrintRunID(1)
        repo.replace(loaded)

    stored = repo.take(OrderID(1))
    assert stored.print_runs[0].id == PrintRunID(1)


def test_rollback_does_not_consume_print_run_id(db_session: Session):
    """A failed replace does not advance the stored print-run id counter.

    :param db_session: the db session.

    :raises RuntimeError: when the operation fails.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    uow = SqlOrderUnitOfWork(db_session)
    content = content_from_run(run, spec, count=1)
    order = make_order(1, content)

    def save_work() -> None:
        """Handles save work.
        """
        uow.orders.save(order)

    uow.transaction(save_work)

    def fail_work() -> None:
        """Handles fail work.

        :raises RuntimeError: when the operation fails.
        """
        existing = uow.orders.take(order.id)
        extra_runs = PrintRunFactory(
            InMemoryCutterRepository(items=dict(ctx.cutters)),
        ).assemble_print_runs(
            existing,
            content.productions,
            allocate_print_run_id=existing.allocate_print_run_id,
        )
        existing.adopt_print_runs(extra_runs)
        uow.orders.replace(existing)
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        uow.transaction(fail_work)

    reloaded = uow.orders.take(order.id)
    extra_runs = PrintRunFactory(
        InMemoryCutterRepository(items=dict(ctx.cutters)),
    ).assemble_print_runs(
        reloaded,
        content.productions,
        allocate_print_run_id=reloaded.allocate_print_run_id,
    )
    reloaded.adopt_print_runs(extra_runs)
    assert reloaded.print_runs[0].id == PrintRunID(1)