"""Ports for pricing an order without importing the pricing package."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from backend.new_core.product import Product
from backend.new_core.values import Money

if TYPE_CHECKING:
    from backend.new_core.order.order import Order


__all__ = ["OrderPriceReport", "OrderPricing"]


class OrderPriceReport(Protocol):
    """Priced product, order total, income, and imposition counts."""

    @property
    def product_price(self) -> Money: ...

    @property
    def order_price(self) -> Money: ...

    @property
    def income(self) -> Money: ...

    @property
    def impositions(self) -> tuple[int, ...]: ...


class OrderPricing(Protocol):
    """Prices assembled orders and validates binding for a product and count."""

    def check_binding(self, product: Product, count: int) -> None:
        """Validates order count and binding material for the product.

        :param product: the product.
        :param count: the count.

        :raises InvalidInput: if the count or binding is invalid.
        """
        ...

    def report(self, order: Order) -> OrderPriceReport:
        """Prices the order after tax compensation.

        :param order: the order.

        :raises CatalogNotFound: if a catalog id from a run or binding is missing.
        :raises InvalidInput: if a strip spring is shorter than the binding.
        :raises UnsupportedRunOperation: if an operation type is not supported.

        :return: the price report.
        """
        ...