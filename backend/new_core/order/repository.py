"""Order persistence contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.store import EntityRepository
from backend.new_core.order.order import Order, OrderID

__all__ = [
    "OrderNotFound",
    "OrderIdOccupied",
    "OrderRepository",
]

OrderStoreOperation = Literal["take", "save", "replace", "delete"]


class OrderNotFound(Exception):
    """Reports that there is no order with this id."""

    def __init__(
        self,
        operation: OrderStoreOperation,
        order_id: OrderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param order_id: id of the order.
        """
        super().__init__(f"{operation}: заказа нет, id={order_id.value}")


class OrderIdOccupied(Exception):
    """Reports that an order id is already stored."""

    def __init__(
        self,
        operation: OrderStoreOperation,
        order_id: OrderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param order_id: id of the order.
        """
        self.order_id = order_id
        super().__init__(f"{operation}: заказ уже есть, id={order_id.value}")


class OrderRepository(EntityRepository[Order, OrderID], Protocol):
    """Entity repository. Loads and stores customer orders by identity."""

    def take(self, order_id: OrderID) -> Order:
        """Returns the order with this id.

        :param order_id: id of the order.

        :raises OrderNotFound: if there is no order.
"""
        ...

    def next_id(self) -> OrderID:
        """Returns the next likely free order id (max stored id + 1, or 0 if empty).

        This is a peek: repeated calls without an intervening ``save`` return the same
        value. The store does not use a sequence or ``nextval``; allocation happens only
        on ``save``.

        :return: the OrderID result.
"""
        ...

    def save(self, order: Order) -> None:
        """Stores the order under its id.

        :param order:

        :raises OrderIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, order: Order) -> None:
        """Overwrites an existing order and its product graph.

        :param order:

        :raises OrderNotFound: if there is no order with this id.
        """
        ...

    def take_latest(self, limit: int) -> tuple[Order, ...]:
        """Returns stored orders with the largest ids first.

        :param limit: maximum row count. Zero: an empty tuple.
"""
        ...

    def delete(self, order_id: OrderID) -> None:
        """Removes the order with this id.

        :param order_id:

        :raises OrderNotFound: if there is no order.
        """
        ...
