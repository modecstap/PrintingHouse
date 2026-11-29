"""Use cases that list reference orders and store new references."""

from __future__ import annotations

from backend.new_core.order.order import Order
from backend.new_core.order.repository import OrderRepository
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceRepository,
)


__all__ = ["ReferenceOrderService"]

class ReferenceOrderService:
    """Loads exemplar orders behind references and saves new reference rows."""

    def __init__(
        self,
        references: ReferenceRepository,
        orders: OrderRepository,
    ) -> None:
        """Remembers the reference catalog and order store.

        :param references: the references.
        :param orders: the orders.
        """
        self._references = references
        self._orders = orders

    def references(self) -> tuple[Reference, ...]:
        """Returns every stored reference.

        :return: the tuple[Reference, ...] result.
        """
        return self._references.all()

    def save(self, reference: Reference) -> None:
        """Stores a reference after the linked order exists.

        :param reference:

        :raises OrderNotFound: if the linked order id is missing.
        :raises ReferenceAlreadyExists: if this reference value is already stored.
        """
        self._orders.take(reference.order_id)
        self._references.new(reference)

    def reference_orders(self) -> tuple[Order, ...]:
        """Loads the order for each stored reference.

        :raises OrderNotFound: if any linked order id is missing.

        :return: the tuple[Order, ...] result.
        """
        return tuple(
            self._orders.take(reference.order_id)
            for reference in self._references.all()
        )
