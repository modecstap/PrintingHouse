"""Customer orders and print runs."""

from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import (
    Order,
    OrderContent,
    OrderID,
    page_productions,
)
from backend.new_core.order.repository import (
    OrderIdOccupied,
    OrderNotFound,
    OrderRepository,
)
from backend.new_core.order.unit_of_work import OrderUnitOfWork


__all__ = [
    "Order",
    "OrderContent",
    "OrderID",
    "OrderFactory",
    "OrderIdOccupied",
    "OrderIdAllocationFailed",
    "OrderNotFound",
    "OrderReferenced",
    "OrderRepository",
    "OrderService",
    "OrderUnitOfWork",
    "page_productions",
]


def __getattr__(name: str):
    if name in {"OrderService", "OrderIdAllocationFailed", "OrderReferenced"}:
        from backend.new_core.order import service as _service
        return getattr(_service, name)
    raise AttributeError(name)