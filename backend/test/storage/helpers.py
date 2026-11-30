"""Shared assertions and product builders for storage tests."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import NamedTuple

from backend.new_core.order.order import Order
from backend.new_core.product import AdditionalWork, Product
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.order.order import OrderContent, OrderID
from backend.new_core.operations import ProductionSetup
from backend.new_core.product import PageSpecification
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent

__all__ = [
    "TEST_ORDER_CREATED_AT",
    "make_order",
    "assembly_additional_work",
    "zero_printer_prices",
    "sequential_printer_prices",
    "sample_printer",
    "product_from_run",
    "content_from_run",
    "assert_print_run_equal",
    "WORKED_PAGE_COUNT",
]

WORKED_PAGE_COUNT = 3


class PreparedProduct(NamedTuple):
    """Product pages and the setup that produces each page."""

    product: Product
    productions: dict[PageSpecification, ProductionSetup]


TEST_ORDER_CREATED_AT = datetime(2026, 6, 15, 12, 0, 0, tzinfo=UTC)


def make_order(
    order_id: int,
    content: OrderContent,
    *,
    created_at: datetime = TEST_ORDER_CREATED_AT,
) -> Order:
    """Builds order.

    :param order_id: id of the order.
    :param content: the content.
    :param created_at: the created at.

    :return: the Order result.
    """
    order = Order(
        id=OrderID(order_id),
        product=content.product,
        count=content.count,
        description=content.description,
        created_at=created_at,
    )
    order.produce(content.productions)
    return order


def assembly_additional_work(
    *,
    price: Decimal = Decimal(999),
    markup: Percent = Percent(0),
) -> AdditionalWork:
    """Handles assembly additional work.

    :param price: the price.
    :param markup: the markup.

    :return: the AdditionalWork result.
    """
    return AdditionalWork(
        name="сборка",
        price=Money(price),
        description="склейка",
        markup=markup,
    )


def zero_printer_prices() -> PrinterPrices:
    """Handles zero printer prices.

    :return: the PrinterPrices result.
    """
    zero = Money(Decimal(0))
    return PrinterPrices(
        startup=zero,
        cyan=zero,
        magenta=zero,
        yellow=zero,
        black=zero,
    )


def sequential_printer_prices() -> PrinterPrices:
    """Handles sequential printer prices.

    :return: the PrinterPrices result.
    """
    return PrinterPrices(
        startup=Money(Decimal("1")),
        cyan=Money(Decimal("2")),
        magenta=Money(Decimal("3")),
        yellow=Money(Decimal("4")),
        black=Money(Decimal("5")),
    )


def sample_printer(
    printer_id: int,
    name: str,
    *,
    prices: PrinterPrices | None = None,
) -> Printer:
    """Handles sample printer.

    :param printer_id: id of the printer.
    :param name: the name.
    :param prices: the prices.

    :return: the Printer result.
    """
    return Printer(
        id=PrinterID(printer_id),
        name=name,
        prices=prices or sequential_printer_prices(),
    )


def product_from_run(
    run: PrintRun,
    *,
    extra_run: PrintRun | None = None,
    parts_markup: Percent = Percent(0),
    binding_markup: Percent = Percent(0),
    operations: tuple[AdditionalWork, ...] | None = None,
) -> PreparedProduct:
    """Builds a product whose pages are the worked-run page count.

    :param run: the run.
    :param extra_run: a second page specification, when the product has two.
    :param parts_markup: the parts markup.
    :param binding_markup: the binding markup.
    :param operations: additional work. Defaults to one assembly line.

    :return: the PreparedProduct result.
    """
    if operations is None:
        operations = (assembly_additional_work(),)
    runs = (run,) if extra_run is None else (run, extra_run)
    pages: dict[PageSpecification, int] = {}
    productions: dict[PageSpecification, ProductionSetup] = {}
    for item in runs:
        pages[item.specification] = WORKED_PAGE_COUNT
        productions[item.specification] = item.production
    return PreparedProduct(
        Product(
            parts_markup=parts_markup,
            binding_markup=binding_markup,
            pages=pages,
            operations=operations,
        ),
        productions,
    )


def content_from_run(
    run: PrintRun,
    *,
    count: int,
    description: str = "",
    parts_markup: Percent = Percent(0),
    binding_markup: Percent = Percent(0),
    extra_run: PrintRun | None = None,
    operations: tuple[AdditionalWork, ...] | None = None,
) -> OrderContent:
    """Order content for one worked run.

    :param run: the run.
    :param count: the count.
    :param description: the description.
    :param parts_markup: the parts markup.
    :param extra_run: a second page specification.
    :param operations: additional work.

    :return: the OrderContent result.
    """
    prepared = product_from_run(
        run,
        extra_run=extra_run,
        parts_markup=parts_markup,
        binding_markup=binding_markup,
        operations=operations,
    )
    return OrderContent(
        product=prepared.product,
        count=count,
        description=description,
        productions=prepared.productions,
    )


def assert_print_run_equal(stored: PrintRun, expected: PrintRun) -> None:
    """Handles assert print run equal.

    :param stored: the stored.
    :param expected: the expected.
    """
    assert stored.id == expected.id
    assert stored.page_needed == expected.page_needed
    assert stored.specification == expected.specification
    assert stored.production == expected.production
    assert stored.imposition == expected.imposition
