"""Order unit of work transaction boundaries."""

import pytest
from sqlalchemy.orm import Session

from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.new_core.order.repository import OrderNotFound
from backend.storage.order.unit_of_work import SqlOrderUnitOfWork
from backend.test.new_core.in_memory_repositories import InMemoryCutterRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order


__all__ = [
    "test_transaction_rolls_back_orders_and_print_runs",
    "test_transaction_commits_orders_and_print_runs",
    "test_rollback_does_not_rewind_order_id_sequence",
    "test_rollback_does_not_consume_print_run_id",
]

def test_transaction_rolls_back_orders_and_print_runs(db_session: Session):
    """Any exception empties both stores.

    :param db_session: the db session.

    :raises RuntimeError: when the operation fails.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    uow = SqlOrderUnitOfWork(db_session)
    order = make_order(4, content_from_run(run, spec, count=2))

    def work() -> None:
        """Handles work.

        :raises RuntimeError: when the operation fails.
        """
        uow.orders.save(order)
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        uow.transaction(work)

    with pytest.raises(OrderNotFound):
        uow.orders.take(order.id)


def test_transaction_commits_orders_and_print_runs(db_session: Session):
    """Successful work persists both repositories.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    uow = SqlOrderUnitOfWork(db_session)
    order = make_order(8, content_from_run(run, spec, count=2))

    def work() -> None:
        """Handles work.
        """
        uow.orders.save(order)

    uow.transaction(work)

    stored = uow.orders.take(order.id)
    assert stored == order
    assert len(stored.print_runs) == 1


def test_rollback_does_not_rewind_order_id_sequence(db_session: Session):
    """``order_id_seq`` keeps advancing after a rolled-back save attempt.

    :param db_session: the db session.

    :raises RuntimeError: when the operation fails.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    uow = SqlOrderUnitOfWork(db_session)
    order = make_order(0, content_from_run(run, spec, count=1))

    assert uow.orders.next_id() == OrderID(0)
    db_session.commit()

    def work() -> None:
        """Handles work.

        :raises RuntimeError: when the operation fails.
        """
        uow.orders.save(order)
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        uow.transaction(work)

    assert uow.orders.next_id() == OrderID(1)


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
        """Persists the baseline order."""
        uow.orders.save(order)

    uow.transaction(save_work)

    def fail_work() -> None:
        """Fails after adopting a new print run.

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
