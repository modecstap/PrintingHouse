"""Shared assertions and product builders for storage tests."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime
from decimal import Decimal
from typing import NamedTuple

from backend.new_core.coating import Coating
from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.materials.film import FilmDensity, FilmID, LaminateKind, RollFilm
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.order.order import Order
from backend.new_core.product import AdditionalWork, Product
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.order.order import OrderContent, OrderID
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.product import PageSpecification
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterRepository,
    InMemoryFilmRepository,
    InMemoryLaminatorRepository,
    InMemorySheetRepository,
)

def page_operations_from_run(run: PrintRun) -> PageOperations:
    """Builds page operations from a run's imposition sheet and operation keys.

    :param run: an assembled print run.

    :return: the PageOperations result.
    """
    print_op: Print | None = None
    laminate: Laminate | None = None
    die_cut: DieCut | None = None
    cut: Cut | None = None
    for operation in run.operations:
        if isinstance(operation, Print):
            print_op = operation
        elif isinstance(operation, Laminate):
            laminate = operation
        elif isinstance(operation, DieCut):
            die_cut = operation
        elif isinstance(operation, Cut):
            cut = operation
    return PageOperations(
        press_sheet=run.imposition.press_sheet,
        print=print_op,
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )


__all__ = [
    "page_operations_from_run",
    "TEST_ORDER_CREATED_AT",
    "make_order",
    "assembly_additional_work",
    "zero_printer_prices",
    "sequential_printer_prices",
    "sample_printer",
    "product_from_run",
    "content_from_run",
    "assert_print_run_equal",
    "assert_order_persisted_equal",
    "WORKED_PAGE_COUNT",
]

WORKED_PAGE_COUNT = 3


class PreparedProduct(NamedTuple):
    """Product pages and the page operations that produce each page."""

    product: Product
    productions: dict[PageSpecification, PageOperations]


TEST_ORDER_CREATED_AT = datetime(2026, 6, 15, 12, 0, 0, tzinfo=UTC)


def _cutters_for_productions(
    productions: dict[PageSpecification, PageOperations],
) -> InMemoryCutterRepository:
    items: dict[CutterID, Cutter] = {}
    for ops in productions.values():
        if ops.cut is not None:
            cutter_id = ops.cut.cutter_id
            if cutter_id not in items:
                items[cutter_id] = Cutter(cutter_id, "test", max_stack=50)
    return InMemoryCutterRepository(items=items)


def _film_laminator_repos_for_productions(
    productions: dict[PageSpecification, PageOperations],
) -> tuple[InMemoryFilmRepository, InMemoryLaminatorRepository]:
    films: dict[FilmID, RollFilm] = {}
    laminators: dict[LaminatorID, Laminator] = {}
    zero = Money.zero()
    for ops in productions.values():
        if ops.laminate is None:
            continue
        laminate = ops.laminate
        if laminate.film not in films:
            films[laminate.film] = RollFilm(
                id=laminate.film,
                name="test film",
                price=zero,
                density=FilmDensity(77),
                coating=Coating("test"),
            )
        laminator_id = laminate.laminator_id
        if laminator_id not in laminators:
            laminators[laminator_id] = Laminator(
                id=laminator_id,
                name="test laminator",
                startup=zero,
                kind=LaminateKind.ROLL,
            )
    return (
        InMemoryFilmRepository(items=films),
        InMemoryLaminatorRepository(items=laminators),
    )


def make_order(
    order_id: int,
    content: OrderContent,
    *,
    sheets: Mapping[SheetID, Sheet],
    created_at: datetime = TEST_ORDER_CREATED_AT,
) -> Order:
    """Builds order.

    :param order_id: id of the order.
    :param content: the content.
    :param sheets: press sheets keyed by id for run assembly.
    :param created_at: the created at.

    :return: the Order result.
    """
    cutters = _cutters_for_productions(content.productions)
    films, laminators = _film_laminator_repos_for_productions(content.productions)
    sheet_repo = InMemorySheetRepository(items=dict(sheets))
    runs, next_id = PrintRunFactory(
        cutters,
        films,
        laminators,
        sheet_repo,
    ).assemble_print_runs(
        content.product,
        content.count,
        content.productions,
        starting_run_id=0,
    )
    return Order(
        id=OrderID(order_id),
        product=content.product,
        count=content.count,
        description=content.description,
        created_at=created_at,
        print_runs=runs,
        next_print_run_id=next_id,
    )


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
    specification: PageSpecification,
    *,
    extra_run: tuple[PrintRun, PageSpecification] | None = None,
    parts_markup: Percent = Percent(0),
    binding_markup: Percent = Percent(0),
    operations: tuple[AdditionalWork, ...] | None = None,
) -> PreparedProduct:
    """Builds a product whose pages are the worked-run page count.

    :param run: the run.
    :param specification: page specification for the run.
    :param extra_run: a second page and its specification.
    :param parts_markup: the parts markup.
    :param binding_markup: the binding markup.
    :param operations: additional work. Defaults to one assembly line.

    :return: the PreparedProduct result.
    """
    if operations is None:
        operations = (assembly_additional_work(),)
    if extra_run is None:
        page_runs = ((run, specification),)
    else:
        page_runs = ((run, specification), extra_run)
    pages: dict[PageSpecification, int] = {}
    productions: dict[PageSpecification, PageOperations] = {}
    for item, spec in page_runs:
        pages[spec] = WORKED_PAGE_COUNT
        productions[spec] = page_operations_from_run(item)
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
    specification: PageSpecification,
    *,
    count: int,
    description: str = "",
    parts_markup: Percent = Percent(0),
    binding_markup: Percent = Percent(0),
    extra_run: tuple[PrintRun, PageSpecification] | None = None,
    operations: tuple[AdditionalWork, ...] | None = None,
) -> OrderContent:
    """Order content for one worked run.

    :param run: the run.
    :param specification: page specification for the run.
    :param count: the count.
    :param description: the description.
    :param parts_markup: the parts markup.
    :param binding_markup: the binding markup.
    :param extra_run: a second page and its specification.
    :param operations: additional work.

    :return: the OrderContent result.
    """
    prepared = product_from_run(
        run,
        specification,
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
    assert stored.imposition == expected.imposition
    assert stored.operations == expected.operations
    assert stored.chroma == expected.chroma
    assert stored.lamination == expected.lamination
    assert stored.page_target == expected.page_target


def assert_order_persisted_equal(
    loaded: Order,
    expected: Order,
    *,
    expected_is_corrupt: bool | None = None,
) -> None:
    """Compares persisted order fields; entity equality is by id only.

    :param loaded: order reloaded from storage.
    :param expected: order that was saved.
    :param expected_is_corrupt: when set, asserts ``loaded.is_corrupt``.
    """
    assert loaded.id == expected.id
    assert loaded.product == expected.product
    assert loaded.count == expected.count
    assert loaded.description == expected.description
    assert loaded.created_at == expected.created_at
    assert loaded.next_print_run_id == expected.next_print_run_id
    assert len(loaded.print_runs) == len(expected.print_runs)
    for stored_run, expected_run in zip(
        loaded.print_runs,
        expected.print_runs,
        strict=True,
    ):
        assert_print_run_equal(stored_run, expected_run)
    if expected_is_corrupt is not None:
        assert loaded.is_corrupt == expected_is_corrupt