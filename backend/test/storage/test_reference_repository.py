"""Reference repository value semantics."""

import pytest
from sqlalchemy.orm import Session

from backend.new_core.order.order import OrderID
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceNotFound,
)
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.reference.repository import SqlReferenceRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order


__all__ = [
    "test_reference_new_appends_in_insertion_order",
    "test_reference_new_duplicate_raises",
    "test_reference_delete_missing_raises",
]

def test_reference_new_appends_in_insertion_order(db_session: Session):
    """``all`` returns rows in store order.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    orders = SqlOrderRepository(db_session)
    refs = SqlReferenceRepository(db_session)
    order = make_order(6, content_from_run(run, count=1))

    with db_session.begin():
        orders.save(order)
        refs.new(Reference(name="first", description="a", order_id=order.id))
        refs.new(Reference(name="second", description="b", order_id=order.id))

    loaded = refs.all()
    assert [(row.name, row.description) for row in loaded] == [
        ("first", "a"),
        ("second", "b"),
    ]


def test_reference_new_duplicate_raises(db_session: Session):
    """``new`` rejects an identical name, description, and order id.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    orders = SqlOrderRepository(db_session)
    refs = SqlReferenceRepository(db_session)
    order = make_order(7, content_from_run(run, count=1))
    ref = Reference(name="dup", description="x", order_id=order.id)

    with db_session.begin():
        orders.save(order)
        refs.new(ref)

    with db_session.begin():
        with pytest.raises(ReferenceAlreadyExists):
            refs.new(ref)


def test_reference_delete_missing_raises(db_session: Session):
    """``delete`` reports a value that was never stored.

    :param db_session: the db session.
    """
    refs = SqlReferenceRepository(db_session)
    ref = Reference(name="gone", description="y", order_id=OrderID(1))

    with db_session.begin():
        with pytest.raises(ReferenceNotFound):
            refs.delete(ref)