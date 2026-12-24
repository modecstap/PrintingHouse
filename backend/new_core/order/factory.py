"""Builds orders with ids from the store."""

from datetime import UTC, datetime

from backend.new_core.order.order import Order
from backend.new_core.product import Product
from backend.new_core.order.repository import OrderRepository


__all__ = ["OrderFactory"]

class OrderFactory:
    """Allocates order ids and builds orders."""

    def __init__(self, orders: OrderRepository) -> None:
        """Initializes this instance.

        :param orders: the orders.
        """
        self._orders = orders

    def create(
            self,
            product: Product,
            count: int,
            description: str = "") -> Order:
        """Builds an order with a generated id.

        :param product: the product.
        :param count: the count.
        :param description: the description.

        :return: the Order result.
        """
        return Order(
            id=self._orders.next_id(),
            product=product,
            count=count,
            description=description,
            created_at=datetime.now(UTC),
            print_runs=(),
            next_print_run_id=0,
        )
