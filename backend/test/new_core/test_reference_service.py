"""Behavior of reference catalog use cases."""

import pytest

from backend.new_core.order.order import Order, OrderID
from backend.new_core.values.percent import Percent
from backend.new_core.product import Product
from backend.new_core.order.repository import OrderNotFound
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import ReferenceAlreadyExists
from backend.new_core.reference import ReferenceOrderService
from backend.test.new_core.in_memory_repositories import (
    InMemoryOrderRepository,
    InMemoryReferenceRepository,
)
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT


__all__ = [
    "test_references_returns_stored_rows_in_order",
    "test_save_stores_reference_when_order_exists",
    "test_save_raises_when_order_is_missing",
    "test_save_raises_when_reference_already_exists",
    "test_reference_orders_loads_orders_in_reference_order",
]

def _service(
    orders: InMemoryOrderRepository | None = None,
    references: InMemoryReferenceRepository | None = None,
) -> ReferenceOrderService:
    """Handles service.

    :param orders: the orders.
    :param references: the references.

    :return: the ReferenceOrderService result.
    """
    return ReferenceOrderService(
        references=references or InMemoryReferenceRepository(),
        orders=orders or InMemoryOrderRepository(),
    )


def test_references_returns_stored_rows_in_order():
    """Handles test references returns stored rows in order.
    """
    refs = InMemoryReferenceRepository()
    refs.new(Reference(name="a", description="one", order_id=OrderID(1)))
    refs.new(Reference(name="b", description="two", order_id=OrderID(2)))

    assert _service(references=refs).references() == refs.all()


def test_save_stores_reference_when_order_exists():
    """Handles test save stores reference when order exists.
    """
    run, _, _, _, _, spec = build_worked_run(
        with_laminate=False,
        with_cut=False,
    )
    order = Order(
        id=OrderID(3),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={spec: 1},
            operations=()),
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    orders = InMemoryOrderRepository(orders={order.id: order})
    refs = InMemoryReferenceRepository()
    service = _service(orders=orders, references=refs)
    row = Reference(name="ref", description="desc", order_id=order.id)

    service.save(row)

    assert refs.all() == (row,)


def test_save_raises_when_order_is_missing():
    """Handles test save raises when order is missing.
    """
    with pytest.raises(OrderNotFound):
        _service().save(
            Reference(name="ref", description="desc", order_id=OrderID(99)),
        )


def test_save_raises_when_reference_already_exists():
    """Duplicate name, description, and order id are rejected at save.
    """
    run, _, _, _, _, spec = build_worked_run(
        with_laminate=False,
        with_cut=False,
    )
    order = Order(
        id=OrderID(5),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={spec: 1},
            operations=()),
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    orders = InMemoryOrderRepository(orders={order.id: order})
    refs = InMemoryReferenceRepository()
    service = _service(orders=orders, references=refs)
    row = Reference(name="ref", description="desc", order_id=order.id)

    service.save(row)

    with pytest.raises(ReferenceAlreadyExists):
        service.save(row)


def test_reference_orders_loads_orders_in_reference_order():
    """Handles test reference orders loads orders in reference order.
    """
    run, _, _, _, _, spec = build_worked_run(
        with_laminate=False,
        with_cut=False,
    )
    first = Order(
        id=OrderID(1),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={spec: 1},
            operations=()),
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    second = Order(
        id=OrderID(2),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={spec: 1},
            operations=()),
        count=2,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    orders = InMemoryOrderRepository(
        orders={first.id: first, second.id: second})
    refs = InMemoryReferenceRepository()
    refs.new(Reference(name="b", description="", order_id=second.id))
    refs.new(Reference(name="a", description="", order_id=first.id))

    loaded = _service(orders=orders, references=refs).reference_orders()

    assert loaded == (second, first)