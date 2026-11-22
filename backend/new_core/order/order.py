"""Code for new_core.order.order.py.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime

from backend.new_core.errors import InvalidInput
from backend.new_core.order.product import Product
from backend.new_core.order.production import (
    ProductionSetup,
    check_production,
)
from backend.new_core.page_specification import PageSpecification
from backend.new_core.print_run.print_run import PrintRun, PrintRunID


__all__ = [
    "OrderID",
    "OrderContent",
    "Order",
    "ProductionSetup",
]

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
    """Order.
    """

    def __init__(
            self,
            id: OrderID,  # pylint: disable=redefined-builtin
            product: Product,
            count: int,
            description: str,
            created_at: datetime,
            productions: Mapping[PageSpecification, ProductionSetup] | None = None,
    ) -> None:
        """Rejects a negative order count.

        :param id: the id.
        :param product: the product.
        :param count: the count.
        :param description: the description.
        :param created_at: the created at.
        :param productions: how each page specification is produced.

        :raises InvalidInput: if count is below zero.
        """
        if count < 0:
            raise InvalidInput(
                "order",
                f"количество меньше 0, количество={count}",
            )
        self.id = id
        self.description = description
        self.created_at = created_at
        self.product = product
        self.count = count
        self.productions = {} if productions is None else dict(productions)
        self.print_runs: list[PrintRun] = []

    def produce(
            self,
            productions: Mapping[PageSpecification, ProductionSetup],
            new_run_id: Callable[[], PrintRunID],
    ) -> None:
        """Builds one print run for every page of the product.

        ``page_needed`` is the order count times the page count, so waste
        and volume markup follow the whole job. The page price itself stays
        per product and is scaled by the order count later.

        :param productions: one setup for each page specification.
        :param new_run_id: allocates the next print run id for this order.

        :raises InvalidInput: if the setups do not match the pages, or a run
            cannot be imposed.
        """
        if set(productions) != set(self.product.pages):
            raise InvalidInput(
                subject="order",
                reason="настройки производства не совпадают со страницами",
            )
        planned: list[tuple[PageSpecification, int, ProductionSetup]] = []
        for spec, page_count in self.product.pages.items():
            setup = productions[spec]
            check_production(spec, setup)
            planned.append((spec, page_count, setup))
        runs: list[PrintRun] = []
        for spec, page_count, setup in planned:
            runs.append(
                PrintRun(
                    id=new_run_id(),
                    page_needed=self.count * page_count,
                    specification=spec,
                    production=setup,
                ),
            )
        self.productions = dict(productions)
        self.print_runs = runs

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Order):
            return NotImplemented
        return (
            self.id == other.id
            and self.product == other.product
            and self.count == other.count
            and self.description == other.description
            and self.created_at == other.created_at
            and self.productions == other.productions
        )
