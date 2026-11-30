"""Code for new_core.order.order.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime

from backend.new_core.errors import InvalidInput
from backend.new_core.product import PageSpecification, Product
from backend.new_core.operations import ProductionSetup
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID


__all__ = [
    "OrderID",
    "OrderContent",
    "Order",
    "page_productions",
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
    productions: dict[PageSpecification, ProductionSetup] = field(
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

    def produce(
            self,
            productions: Mapping[PageSpecification, ProductionSetup],
    ) -> None:
        """Builds one print run for every page of the product.

        ``page_needed`` is the order count times the product's block-sheet
        count for the block, so waste and volume markup follow the whole
        job. The page price itself stays per product and is scaled by the
        order count later.

        :param productions: one setup for each page specification.

        :raises InvalidInput: if production keys do not match product pages;
            if a setup does not satisfy its page specification; or if a
            print run cannot be built.
        """
        if set(productions) != set(self.product.pages):
            raise InvalidInput(
                subject="order",
                reason="настройки производства не совпадают со страницами",
            )

        next_id = self._next_print_run_id
        runs: list[PrintRun] = []
        for spec in self.product.pages:
            setup = productions[spec]
            spread = self.product.press_spread(spec)
            setup.satisfy(spec, spread)
            runs.append(
                PrintRun(
                    id=PrintRunID(next_id),
                    page_needed=self.count * self.product.printed_pieces(spec),
                    specification=spec,
                    production=setup,
                    press_spread=spread,
                ),
            )
            next_id += 1
        self.print_runs = runs
        self._next_print_run_id = next_id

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


def page_productions(
        order: Order,
) -> dict[PageSpecification, ProductionSetup]:
    """Production setup per page from the order's print runs.

    :param order: the order.

    :return: one setup for each page specification in the runs.
    """
    return {run.specification: run.production for run in order.print_runs}
