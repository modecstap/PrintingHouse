"""Code for new_core.order.order.py.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime

from backend.new_core.errors import InvalidInput
from backend.new_core.operations import PageOperations
from backend.new_core.product import PageSpecification, Product
from backend.new_core.order.print_run import PrintRun, PrintRunID


__all__ = [
    "OrderID",
    "OrderContent",
    "Order",
    "require_order_count",
]


def require_order_count(count: int) -> None:
    """Rejects order count below one.

    :param count: the count.

    :raises InvalidInput: if count is less than 1.
    """
    if count < 1:
        raise InvalidInput(
            "order",
            f"количество меньше 1, количество={count}",
        )

@dataclass(frozen=True, slots=True)
class OrderID:
    """Value Object. Stable identifier of a customer order."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "order id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class OrderContent:  # pylint: disable=too-few-public-methods
    """Product, count, and description shared by order mutations."""

    product: Product
    count: int
    description: str = field(default="")
    productions: dict[PageSpecification, PageOperations] = field(
        default_factory=dict,
    )


class Order:
    """Entity. A customer order identified by OrderID.
    """

    def __init__(
            self,
            id: OrderID,  # pylint: disable=redefined-builtin
            product: Product,
            count: int,
            description: str,
            created_at: datetime,
            print_runs: Sequence[PrintRun],
            next_print_run_id: int,
    ) -> None:
        """Builds an order from a fully assembled graph.

        :param id: the id.
        :param product: the product.
        :param count: the count.
        :param description: the description.
        :param created_at: the created at.
        :param print_runs: print runs in product page order.
        :param next_print_run_id: next local print run id for this order.
        """
        self._id = id
        self._description = description
        self._created_at = created_at
        self._product = product
        self._count = count
        self._print_runs = tuple(print_runs)
        self._next_print_run_id = next_print_run_id
        self._corrupt = False

    @property
    def id(self) -> OrderID:
        """Stable identifier of this order."""
        return self._id

    @property
    def description(self) -> str:
        """Customer-facing description."""
        return self._description

    @property
    def created_at(self) -> datetime:
        """When the order was created."""
        return self._created_at

    @property
    def product(self) -> Product:
        """Product definition for this order."""
        return self._product

    @property
    def count(self) -> int:
        """How many copies of the product were ordered."""
        return self._count

    @property
    def print_runs(self) -> tuple[PrintRun, ...]:
        """Print runs in product page order."""
        return self._print_runs

    @property
    def next_print_run_id(self) -> int:
        """Next local print run id to assign on assembly."""
        return self._next_print_run_id

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(
            self,
            product: Product,
            count: int,
            description: str,
            print_runs: Sequence[PrintRun],
            next_print_run_id: int,
    ) -> None:
        """Replaces product content and print runs while keeping id and created_at.

        :param product: the new product.
        :param count: the new copy count.
        :param description: the new description.
        :param print_runs: assembled print runs in product page order.
        :param next_print_run_id: next local print run id after assembly.

        :raises InvalidInput: if count is below one or print runs do not match pages.
        """
        require_order_count(count)
        if len(print_runs) != len(product.pages):
            raise InvalidInput(
                subject="order",
                reason="настройки производства не совпадают со страницами",
            )
        self._product = product
        self._count = count
        self._description = description
        self._print_runs = tuple(print_runs)
        self._next_print_run_id = next_print_run_id

    def mark_corrupt(self) -> None:
        """Marks the order as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Order):
            return NotImplemented
        return self.id == other.id