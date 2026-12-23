"""Customer orders and print runs."""

from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import (
    Order,
    OrderContent,
    OrderID,
    require_order_count,
)
from backend.new_core.order.repository import (
    OrderIdOccupied,
    OrderNotFound,
    OrderRepository,
)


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
    "require_order_count",
]


def __getattr__(name: str):
    if name in {"OrderService", "OrderIdAllocationFailed", "OrderReferenced"}:
        from backend.new_core.order import service as _service
        return getattr(_service, name)
    raise AttributeError(name)