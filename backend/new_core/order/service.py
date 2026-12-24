"""Use cases that quote, save, list, and price orders."""

from __future__ import annotations

from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import (
    Order,
    OrderContent,
    OrderID,
)
from backend.new_core.order.pricing import OrderPriceReport, OrderPricing
from backend.new_core.operations import PageOperations
from backend.new_core.product import PageSpecification, Product
from backend.new_core.order.repository import (
    OrderIdOccupied,
    OrderNotFound,
    OrderRepository,
)
from backend.new_core.errors import StillReferenced
from backend.new_core.reference import ReferenceRepository

__all__ = [
    "OrderReferenced",
    "OrderService",
]


class OrderReferenced(StillReferenced):
    """Reports that delete was refused because a reference points at the order."""

    def __init__(self, order_id: OrderID) -> None:
        """Initializes this instance.

        :param order_id: id of the order.
        """
        super().__init__(f"delete: заказ указан в эталоне, id={order_id.value}")
        self.order_id = order_id


class OrderService:
    """Quotes, saves, lists, and builds price reports for orders."""

    def __init__(
        self,
        orders: OrderRepository,
        order_factory: OrderFactory,
        pricing: OrderPricing,
        references: ReferenceRepository,
    ) -> None:
        """:param orders: the orders.

        :param order_factory: the order factory.
        :param pricing: prices orders and validates binding before persist.
        :param references: reference catalog for delete guard checks.
        """
        self._orders = orders
        self._order_factory = order_factory
        self._pricing = pricing
        self._references = references

    def get_orders(self, limit: int) -> tuple[Order, ...]:
        """Returns the latest orders by id.

        :param limit: the limit.

        :return: the tuple[Order, ...] result.
        """
        return self._orders.take_latest(limit)

    def get_order(self, order_id: OrderID) -> Order:
        """Returns the order with this id.

        :param order_id: id of the order.

        :raises OrderNotFound: if the order does not exist.

        :return: the Order result.
        """
        return self._orders.take(order_id)

    def order_report(self, order_id: OrderID) -> OrderPriceReport:
        """Prices the order after tax compensation.

        :param order_id: id of the order.

        :raises OrderNotFound: if the order does not exist.
        :raises CatalogNotFound: if a catalog id from a run or binding is missing.
        :raises InvalidInput: if a strip spring is shorter than the binding.

        :return: the price report.
        """
        order = self._orders.take(order_id)
        return self._pricing.report(order)

    def quote(
            self,
            product: Product,
            productions: dict[PageSpecification, PageOperations],
            count: int,
    ) -> OrderPriceReport:
        """Prices the product without persisting an order.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.

        :raises CatalogNotFound: if a catalog id is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.

        :return: the price report.
        """
        order = self._order_factory.new(product, productions, count)
        return self._pricing.report(order)

    def save(
            self,
            product: Product,
            productions: dict[PageSpecification, PageOperations],
            count: int,
            description: str = "",
    ) -> OrderID:
        """Persists the order and one print run per page specification.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.
        :param description: the description.

        :raises OrderIdOccupied: if the peeked order id is already stored.
        :raises CatalogNotFound: if a catalog id is missing.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.

        :return: the OrderID result.
        """
        self._pricing.check_binding(product, count)
        order = self._order_factory.new(
            product,
            productions,
            count,
            description,
        )
        self._orders.save(order)
        return order.id

    def replace(
        self,
        order_id: OrderID,
        content: OrderContent,
    ) -> OrderID:
        """Replaces an existing order and its print runs.

        :param order_id: id of the order.
        :param content: the content.

        :raises OrderNotFound: if the order does not exist.
        :raises CatalogNotFound: if a catalog id is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.

        :return: the OrderID result.
        """
        self._pricing.check_binding(content.product, content.count)
        existing = self._orders.take(order_id)
        runs, next_id = self._order_factory.assemble_runs(
            content.product,
            content.count,
            content.productions,
            existing.next_print_run_id,
        )
        existing.replace(
            content.product,
            content.count,
            content.description,
            runs,
            next_id,
        )
        self._orders.replace(existing)
        return order_id

    def delete(self, order_id: OrderID) -> None:
        """Removes the order when no reference points at it.

        :param order_id: id of the order.

        :raises OrderReferenced: if a reference uses this order id.
        :raises OrderNotFound: if the order does not exist.
        """
        for reference in self._references.all():
            if reference.order_id == order_id:
                raise OrderReferenced(order_id)
        self._orders.delete(order_id)