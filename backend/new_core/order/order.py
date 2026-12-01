"""Code for new_core.order.order.py.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime

from backend.new_core.errors import InvalidInput
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.product import PageSpecification, Product
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID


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
    ) -> None:
        """Rejects order count below one.

        :param id: the id.
        :param product: the product.
        :param count: the count.
        :param description: the description.
        :param created_at: the created at.

        :raises InvalidInput: if count is less than 1.
        """
        require_order_count(count)
        self.id = id
        self.description = description
        self.created_at = created_at
        self.product = product
        self.count = count
        self.print_runs: list[PrintRun] = []
        self._next_print_run_id = 0

    def allocate_print_run_id(self) -> PrintRunID:
        """Returns the next print run id for this order and advances the counter.

        :return: a new PrintRunID.
        """
        run_id = PrintRunID(self._next_print_run_id)
        self._next_print_run_id += 1
        return run_id

    def adopt_print_runs(self, runs: Sequence[PrintRun]) -> None:
        """Replaces print runs and continues id allocation from the highest id.

        :param runs: assembled print runs in product page order.
        """
        self.print_runs = list(runs)
        if runs:
            self._next_print_run_id = max(run.id.value for run in runs) + 1

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Order):
            return NotImplemented
        return (
            self.id == other.id
            and self.product == other.product
            and self.count == other.count
            and self.description == other.description
            and self.created_at == other.created_at
            and self.print_runs == other.print_runs
        )