"""Order repository persistence against PostgreSQL."""

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.new_core.order.order import OrderID
from backend.new_core.order.repository import OrderNotFound
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.order.tables import OrderBlockRow
from backend.storage.part.tables import PartRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order


__all__ = [
    "test_save_with_unknown_printer_raises_integrity_error",
    "test_delete_removes_order_parts_and_print_runs",
]


def test_save_with_unknown_printer_raises_integrity_error(db_session: Session):
    """Catalog FK violations stay ``IntegrityError``.

    :param db_session: the db session.
    """
    run, _, _, _, _ctx = build_worked_run()
    repo = SqlOrderRepository(db_session)
    order = make_order(3, content_from_run(run, count=1))

    with pytest.raises(IntegrityError):
        with db_session.begin():
            repo.save(order)


def test_delete_removes_order_parts_and_print_runs(db_session: Session):
    """Delete drops the order row and orphan product parts.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order_id = OrderID(40)
    order = make_order(order_id.value, content_from_run(run, count=2))

    with db_session.begin():
        repo.save(order)
        part_ids = db_session.execute(
            select(OrderBlockRow.part_id).where(
                OrderBlockRow.order_id == order_id.value,
            ),
        ).scalars().all()
    assert part_ids

    with db_session.begin():
        repo.delete(order_id)

    with pytest.raises(OrderNotFound):
        repo.take(order_id)
    for part_id in part_ids:
        assert db_session.get(PartRow, part_id) is None