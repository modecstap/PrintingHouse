"""Behavior of order delete use case."""

import pytest

from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.repository import OrderNotFound
from backend.new_core.reference.reference import Reference
from backend.new_core.application_services.order import (
    OrderReferenced,
    OrderService,
)
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import (
    InMemoryOrderRepository,
    InMemoryReferenceRepository,
    InMemoryUnitOfWork,
)
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    build_worked_run,
    order_service,
)
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT


__all__ = [
    "test_delete_removes_order_when_no_reference_points_at_it",
    "test_delete_raises_order_referenced_and_leaves_stores_unchanged",
    "test_delete_raises_when_order_is_missing",
]


def _stored_order(order_id: int) -> Order:
    run, _, _, _, _ = build_worked_run(
        with_laminate=False,
        with_cut=False,
    )
    return Order(
        id=OrderID(order_id),
        product=Product(
            parts_markup=Percent(0),
            pages={run.specification: 1},
            operations=()),
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
    )


def test_delete_removes_order_when_no_reference_points_at_it():
    order = _stored_order(3)
    uow = InMemoryUnitOfWork(
        orders=InMemoryOrderRepository(orders={order.id: order}),
    )
    service = order_service(uow, _RunPricingFixtures())

    service.delete(order.id)

    with pytest.raises(OrderNotFound):
        service.get_order(order.id)


def test_delete_raises_order_referenced_and_leaves_stores_unchanged():
    order = _stored_order(7)
    refs = InMemoryReferenceRepository()
    refs.new(Reference(name="ref", description="desc", order_id=order.id))
    orders = InMemoryOrderRepository(orders={order.id: order})
    uow = InMemoryUnitOfWork(orders=orders)
    service = order_service(uow, _RunPricingFixtures(), references=refs)
    refs_before = refs.all()

    with pytest.raises(OrderReferenced) as exc_info:
        service.delete(order.id)

    assert exc_info.value.order_id == order.id
    assert service.get_order(order.id) == order
    assert refs.all() == refs_before


def test_delete_raises_when_order_is_missing():
    service = order_service(
        InMemoryUnitOfWork(),
        _RunPricingFixtures(),
    )

    with pytest.raises(OrderNotFound):
        service.delete(OrderID(99))