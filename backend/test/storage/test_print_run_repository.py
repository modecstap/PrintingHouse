"""Print-run repository persistence against PostgreSQL."""

from sqlalchemy.orm import Session

from backend.new_core.order.order import OrderID
from backend.new_core.print_run.print_run import PrintRunID
from backend.storage.print_run.repository import SqlPrintRunRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import (
    insert_catalogs_from_ctx,
    insert_minimal_order_row,
)
from backend.test.storage.helpers import assert_print_run_equal


__all__ = [
    "test_save_all_then_take_all_preserves_order",
    "test_second_save_all_replaces_runs",
    "test_generate_id_starts_at_zero",
]

def _repo(db_session: Session) -> SqlPrintRunRepository:
    """Handles repo.

    :param db_session: the db session.

    :return: the SqlPrintRunRepository result.
    """
    return SqlPrintRunRepository(db_session)


def test_save_all_then_take_all_preserves_order(db_session: Session):
    """Tuple order and block graph survive a round trip.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    insert_minimal_order_row(db_session, 1)
    repo = _repo(db_session)
    runs = (run,)

    with db_session.begin():
        repo.save_all_for_order(OrderID(1), runs)

    loaded = repo.take_all_for_order(OrderID(1))
    assert len(loaded) == 1
    assert_print_run_equal(loaded[0], run)


def test_second_save_all_replaces_runs(db_session: Session):
    """Second write replaces prior runs for the order.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(page_needed=10)
    insert_catalogs_from_ctx(db_session, ctx)
    insert_minimal_order_row(db_session, 1)
    repo = _repo(db_session)

    with db_session.begin():
        repo.save_all_for_order(OrderID(1), (run,))

    run2, _, _, _, _ = build_worked_run(page_needed=20)
    with db_session.begin():
        repo.save_all_for_order(OrderID(1), (run2,))

    loaded = repo.take_all_for_order(OrderID(1))
    assert loaded[0].page_needed == 20


def test_generate_id_starts_at_zero(db_session: Session):
    """Per-order counter returns ``PrintRunID(0)`` first.

    :param db_session: the db session.
    """
    insert_minimal_order_row(db_session, 1)
    repo = _repo(db_session)
    assert repo.generate_id(OrderID(1)) == PrintRunID(0)
    assert repo.generate_id(OrderID(1)) == PrintRunID(1)
