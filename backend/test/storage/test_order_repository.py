"""Order repository persistence against PostgreSQL."""

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.new_core.order.order import OrderID
from backend.new_core.order.repository import OrderNotFound
from backend.new_core.operations.cut.cut import Cut
from backend.storage.equipment.tables import CutterRow
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.order.tables import OrderBlockRow
from backend.storage.part.tables import PartRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order


def _cut_times(run) -> int:
    for operation, times in run.operations.items():
        if isinstance(operation, Cut):
            return times
    raise AssertionError("cut operation missing")


__all__ = [
    "test_save_with_unknown_printer_raises_integrity_error",
    "test_delete_removes_order_parts_and_print_runs",
    "test_reload_keeps_stored_cut_times_after_cutter_max_stack_change",
]


def test_reload_keeps_stored_cut_times_after_cutter_max_stack_change(
    db_session: Session,
):
    """Changing ``Cutter.max_stack`` in the catalog does not reload cut counts.

    :param db_session: the db session.
    """
    run, _, _, cut, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(55, content_from_run(run, spec, count=1))
    before = _cut_times(order.print_runs[0])

    with db_session.begin():
        repo.save(order)

    with db_session.begin():
        row = db_session.get(CutterRow, cut.cutter_id.value)
        assert row is not None
        row.max_stack = 5

    loaded = repo.take(order.id)
    assert _cut_times(loaded.print_runs[0]) == before


def test_save_with_unknown_printer_raises_integrity_error(db_session: Session):
    """Catalog FK violations stay ``IntegrityError``.

    :param db_session: the db session.
    """
    run, _, _, _, _ctx, spec = build_worked_run()
    repo = SqlOrderRepository(db_session)
    order = make_order(3, content_from_run(run, spec, count=1))

    with pytest.raises(IntegrityError):
        with db_session.begin():
            repo.save(order)


def test_delete_removes_order_parts_and_print_runs(db_session: Session):
    """Delete drops the order row and orphan product parts.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order_id = OrderID(40)
    order = make_order(order_id.value, content_from_run(run, spec, count=2))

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