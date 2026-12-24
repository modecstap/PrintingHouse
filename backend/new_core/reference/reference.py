"""Named pointer to an order."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.name import stripped_required_name
from backend.new_core.order import OrderID


__all__ = ["Reference"]

@dataclass(frozen=True, slots=True)
class Reference:
    """Named pointer to an order; value identified by name, description, and order id."""

    name: str
    description: str
    order_id: OrderID

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the name is empty or whitespace-only.
        """
        object.__setattr__(
            self,
            "name",
            stripped_required_name(self.name, "Reference"),
        )