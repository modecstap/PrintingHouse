"""Behavior of order quote and save use cases."""

from dataclasses import dataclass, field, replace

from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.operations.laminate import Laminate
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.product import Lamination
from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.pricing import RunEstimate
from backend.new_core.values import Percent
from backend.new_core.values.money import Money
from backend.new_core.pricing import Accountant, OrderReport
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.equipment.printer import PrinterNotFound
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.film import FilmNotFound
from backend.new_core.order.print_run.errors import UnsupportedRunOperation
from backend.new_core.materials.sheet import SheetID
from backend.new_core.operations import PageOperations
from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.product import PageSpecification, Product
from backend.new_core.order import OrderIdAllocationFailed, OrderService
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.test.new_core.in_memory_repositories import (
    InMemoryOrderRepository,
    InMemoryPrinterRepository,
)
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    _estimate,
    build_worked_run,
    order_service,
    page_operations_from_run,
    pricing_strategy_factory,
    print_run_factory,
)
from backend.test.storage.helpers import (
    TEST_ORDER_CREATED_AT,
    WORKED_PAGE_COUNT,
    content_from_run,
    make_order,
    product_from_run,
)


__all__ = [
    "test_save_persists_imposition_spacing_from_product",
    "test_replace_stores_imposition_spacing_from_product",
    "test_quote_returns_report_and_does_not_write_stores",
    "test_quote_with_two_blocks_reports_two_imposition_counts",
    "test_quote_applies_product_parts_markup_to_each_block",
    "test_quote_with_missing_printer_raises_and_leaves_stores_empty",
    "test_quote_with_missing_film_raises_and_leaves_stores_empty",
    "test_save_persists_order_and_runs",
    "test_save_maps_each_block_to_one_run_in_order",
    "test_two_orders_may_share_the_same_print_run_id_value",
    "test_save_retries_on_occupied_order_id",
    "test_save_raises_after_three_occupied_ids",
    "test_build_run_estimate_rejects_unknown_operation",
    "test_replace_keeps_created_at_and_updates_description",
    "test_save_does_not_retry_on_invalid_input",
    "test_duplicate_page_specification_leaves_order_store_empty",
    "test_laminate_on_dont_spec_quote_save_replace_leave_store_valid",
]

_LAMINATE_ON_DONT_DETAIL = (
    r"^print_run: при ламинации «Нет» операции ламинации нет$"
)

def _create_service(
    orders: InMemoryOrderRepository, ctx: _RunPricingFixtures
) -> OrderService:
    """Handles create service.

    :param orders: the orders.
    :param ctx: shared test fixtures.

    :return: the OrderService result.
    """
    return order_service(orders, ctx)


def _with_spacing(
    run: PrintRun,
    spec: PageSpecification,
    spacing: int,
    ctx: _RunPricingFixtures,
) -> tuple[PageSpecification, PageOperations]:
    """Page specification and operations whose edges use this spacing.

    :param run: the run.
    :param spec: the page specification.
    :param spacing: the spacing.
    :param ctx: shared test fixtures.

    :return: the specification and page operations.
    """
    sheet = ctx.sheets[run.imposition.press_sheet]
    updated_spec = replace(
        spec,
        edges=replace(spec.edges, spacing=spacing),
    )
    ops = page_operations_from_run(run)
    printing = ops.print
    assert printing is not None
    ops = replace(
        ops,
        press_sheet=sheet.id,
        print=replace(printing, sheet=sheet.id),
    )
    return updated_spec, ops


def test_save_persists_imposition_spacing_from_product():
    """Save stores imposition spacing from the product block."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    spec, setup = _with_spacing(run, spec, 5, ctx)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
    )
    productions = {spec: setup}

    order = OrderFactory(orders).create(product, count=1)
    runs, next_id = print_run_factory(ctx).assemble_print_runs(
        product,
        1,
        productions,
        starting_run_id=0,
    )
    order.replace(product, 1, order.description, runs, next_id)
    assert order.print_runs[0].imposition.spacing == 5

    order_id = service.save(product, productions, count=1)
    stored_runs = orders.take(order_id).print_runs
    assert stored_runs[0].imposition.spacing == 5


def test_replace_stores_imposition_spacing_from_product():
    """Replace keeps imposition spacing from the new product."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    order_id = service.save(prepared.product, prepared.productions, count=1)
    spec, setup = _with_spacing(run, spec, 5, ctx)
    updated = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
    )
    service.replace(
        order_id,
        OrderContent(
            product=updated,
            count=2,
            productions={spec: setup},
        ),
    )

    runs = orders.take(order_id).print_runs
    assert runs[0].imposition.spacing == 5


def test_quote_returns_report_and_does_not_write_stores():
    """Quote prices the product and leaves order and print-run maps empty."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    report = service.quote(prepared.product, prepared.productions, count=4)

    assert isinstance(report, OrderReport)
    assert not orders.orders
    assert report.impositions == (6,)


def test_quote_with_two_blocks_reports_two_imposition_counts():
    """Two page specifications yield two imposition counts in page order."""
    run, _, _, _, ctx, spec = build_worked_run(
        target_width=10,
        target_height=20,
        press_width=30,
        press_height=40,
    )
    run2, _, _, _, ctx2, spec2 = build_worked_run(
        target_width=10,
        target_height=20,
        press_width=60,
        press_height=40,
        sheet_id=SheetID(2),
    )
    spec2 = replace(
        spec2,
        chroma=replace(spec2.chroma, name="вторая"),
    )
    for repo, other in ((ctx, ctx2), (ctx2, ctx)):
        repo.printers.update(other.printers)
        repo.press_operators.update(other.press_operators)
        repo.laminators.update(other.laminators)
        repo.laminator_operators.update(other.laminator_operators)
        repo.cutters.update(other.cutters)
        repo.cutter_operators.update(other.cutter_operators)
        repo.sheets.update(other.sheets)
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec, extra_run=(run2, spec2))

    report = service.quote(prepared.product, prepared.productions, count=1)

    assert report.impositions == (6, 12)


def test_quote_applies_product_parts_markup_to_each_block():
    """Ten percent parts markup adds 4.32 per sheet on every assembled block."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    other_spec = replace(spec, chroma=replace(spec.chroma, name="вторая"))
    pages = {spec: WORKED_PAGE_COUNT, other_spec: WORKED_PAGE_COUNT}
    productions = {
        spec: page_operations_from_run(run),
        other_spec: page_operations_from_run(run),
    }
    product = Product(
        parts_markup=Percent(10),
        binding_markup=Percent(0),
        pages=pages,
        operations=(),
    )
    order = OrderFactory(orders).create(product, count=4)
    assembled, _ = print_run_factory(ctx).assemble_print_runs(
        product,
        4,
        productions,
        starting_run_id=0,
    )
    expected_markup = Money(Decimal("4.32"))
    for item in assembled:
        sheet = _estimate(item, ctx, parts_markup=Percent(10)).sheet_report()
        assert sheet.markup == expected_markup


def test_quote_with_missing_printer_raises_and_leaves_stores_empty():
    """A missing printer id raises PrinterNotFound and does not write stores."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    ops = page_operations_from_run(run)
    assert ops.print is not None
    bad_ops = replace(
        ops,
        print=replace(ops.print, printer_id=PrinterID(999)),
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
    )

    with pytest.raises(PrinterNotFound):
        service.quote(product, {spec: bad_ops}, count=4)

    assert not orders.orders


def test_quote_with_missing_film_raises_and_leaves_stores_empty():
    """A missing film id raises FilmNotFound and does not write stores."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)

    spec = replace(spec, film_id=FilmID(999))
    ops = page_operations_from_run(run)
    assert ops.laminate is not None
    ops = replace(ops, laminate=replace(ops.laminate, film=FilmID(999)))
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
    )

    with pytest.raises(FilmNotFound):
        service.quote(product, {spec: ops}, count=4)

    assert not orders.orders


def test_save_persists_order_and_runs():
    """Save returns an order id and stores the order with all runs."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    order_id = service.save(
        prepared.product,
        prepared.productions,
        count=4,
        description="буклет",
    )

    stored = orders.take(order_id)
    assert stored.count == 4
    assert stored.description == "буклет"
    runs = stored.print_runs
    assert len(runs) == 1
    assert runs[0].page_needed == 4 * WORKED_PAGE_COUNT


def test_save_maps_each_block_to_one_run_in_order():
    """Each block becomes one run with required_count order.count times
    block.count."""
    run, _, _, _, ctx, spec = build_worked_run()
    run2, _, _, _, ctx2, spec2 = build_worked_run(
        target_height=20,
        sheet_id=SheetID(2),
        page_needed=5,
    )
    for repo, other in ((ctx, ctx2), (ctx2, ctx)):
        repo.printers.update(other.printers)
        repo.press_operators.update(other.press_operators)
        repo.laminators.update(other.laminators)
        repo.laminator_operators.update(other.laminator_operators)
        repo.cutters.update(other.cutters)
        repo.cutter_operators.update(other.cutter_operators)
        repo.sheets.update(other.sheets)
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec, extra_run=(run2, spec2))
    order_count = 2

    order_id = service.save(
        prepared.product,
        prepared.productions,
        count=order_count,
    )
    runs = orders.take(order_id).print_runs

    assert len(runs) == 2
    assert runs[0].imposition.press_sheet == run.imposition.press_sheet
    assert runs[1].imposition.press_sheet == run2.imposition.press_sheet
    assert runs[0].page_needed == order_count * WORKED_PAGE_COUNT
    assert runs[1].page_needed == order_count * WORKED_PAGE_COUNT


def test_two_orders_may_share_the_same_print_run_id_value():
    """Print run ids are scoped per order.

    Two orders can both use PrintRunID(0).
    """
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    first_id = service.save(prepared.product, prepared.productions, count=4)
    second_id = service.save(prepared.product, prepared.productions, count=4)
    first_runs = orders.take(first_id).print_runs
    second_runs = orders.take(second_id).print_runs

    assert first_runs[0].id == PrintRunID(0)
    assert second_runs[0].id == PrintRunID(0)
    assert first_id != second_id


@dataclass
class _SeededOrderRepository(InMemoryOrderRepository):
    """Returns preset ids then falls back to the base counter."""

    preset: list[int] = field(default_factory=list)

    def next_id(self) -> OrderID:
        """Handles generate id.

        :return: the OrderID result.
        """
        if self.preset:
            return OrderID(self.preset.pop(0))
        return super().next_id()


def test_save_retries_on_occupied_order_id():
    """Save retries with a new id

    when the first allocated id is already stored.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    existing = make_order(
        1,
        content_from_run(run, spec, count=1),
        sheets=ctx.sheets,
    )
    orders = _SeededOrderRepository(
        orders={OrderID(1): existing},
        preset=[1, 2],
    )
    service = _create_service(orders, ctx)

    order_id = service.save(prepared.product, prepared.productions, count=4)

    assert order_id == OrderID(2)
    assert OrderID(1) in orders.orders
    assert orders.take(order_id).count == 4


@dataclass
class _AlwaysOccupiedOrderRepository(InMemoryOrderRepository):
    """Always returns the same occupied id."""

    fixed_id: int = 1

    def next_id(self) -> OrderID:
        """Handles generate id.

        :return: the OrderID result.
        """
        return OrderID(self.fixed_id)


def test_save_raises_after_three_occupied_ids():
    """Three occupied ids yield OrderIdAllocationFailed and empty maps except
    the seed."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    seed = make_order(
        1,
        content_from_run(run, spec, count=1),
        sheets=ctx.sheets,
    )
    orders = _AlwaysOccupiedOrderRepository(
        orders={OrderID(1): seed},
        fixed_id=1,
    )
    service = _create_service(orders, ctx)

    with pytest.raises(OrderIdAllocationFailed) as exc_info:
        service.save(prepared.product, prepared.productions, count=4)

    assert exc_info.value.last_occupied == OrderID(1)
    assert len(orders.orders) == 1
    assert OrderID(1) in orders.orders


def test_build_run_estimate_rejects_unknown_operation() -> None:
    """An unsupported operation type raises UnsupportedRunOperation."""
    run, _, _, _, ctx, spec = build_worked_run()

    class _UnknownOperation:  # pylint: disable=too-few-public-methods
        """Unknown Operation.
        """
        pass

    with pytest.raises(UnsupportedRunOperation, match="Unsupported run operation"):
        pricing_strategy_factory(ctx).create(_UnknownOperation(), run)


def test_replace_keeps_created_at_and_updates_description():
    """Replace updates description and count

    but keeps the original created_at.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    order_id = service.save(
        prepared.product,
        prepared.productions,
        count=4,
        description="старое",
    )
    created_at = orders.take(order_id).created_at

    service.replace(
        order_id,
        OrderContent(
            product=prepared.product,
            count=8,
            description="новое",
            productions=prepared.productions,
        ),
    )
    stored = orders.take(order_id)

    assert stored.count == 8
    assert stored.description == "новое"
    assert stored.created_at == created_at


def test_save_does_not_retry_on_invalid_input():
    """InvalidInput during assemble does not retry and leaves stores empty."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    prepared = product_from_run(run, spec)

    with pytest.raises(InvalidInput):
        service.save(prepared.product, prepared.productions, count=0)

    assert not orders.orders


def test_duplicate_page_specification_leaves_order_store_empty():
    """A repeated page specification is rejected before any order is stored."""
    run, _, _, _, ctx, spec = build_worked_run()
    orders = InMemoryOrderRepository()
    _create_service(orders, ctx)

    with pytest.raises(
        InvalidInput,
        match=r"^Product: спецификация страницы повторяется$",
    ):
        Product(
            parts_markup=Percent(0),
            binding_markup=Percent(0),
            pages=[(spec, WORKED_PAGE_COUNT), (spec, WORKED_PAGE_COUNT)],
            operations=(),
        )

    assert not orders.orders


def _product_laminate_on_dont_specification() -> tuple[
    Product,
    dict[PageSpecification, PageOperations],
]:
    """Product whose spec says no lamination but operations include laminate."""
    run, _, _, _, _, spec = build_worked_run(
        lamination=Lamination.DONT,
        with_laminate=False,
    )
    ops = page_operations_from_run(run)
    laminate = Laminate(
        laminator_id=LaminatorID(1),
        operator_id=LaminatorOperatorID(1),
        film=FilmID(1),
    )
    ops = replace(ops, laminate=laminate)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
    )
    return product, {spec: ops}


def test_laminate_on_dont_spec_quote_save_replace_leave_store_valid():
    """Laminate on DONT spec is rejected on quote, save, and replace."""
    run, _, _, _, ctx, spec = build_worked_run(
        lamination=Lamination.DONT,
        with_laminate=False,
    )
    orders = InMemoryOrderRepository()
    service = _create_service(orders, ctx)
    invalid_product, invalid_productions = _product_laminate_on_dont_specification()

    with pytest.raises(InvalidInput, match=_LAMINATE_ON_DONT_DETAIL):
        service.quote(invalid_product, invalid_productions, count=4)
    assert not orders.orders

    with pytest.raises(InvalidInput, match=_LAMINATE_ON_DONT_DETAIL):
        service.save(invalid_product, invalid_productions, count=4)
    assert not orders.orders

    prepared = product_from_run(run, spec)
    order_id = service.save(
        prepared.product,
        prepared.productions,
        count=3,
        description="до замены",
    )
    with pytest.raises(InvalidInput, match=_LAMINATE_ON_DONT_DETAIL):
        service.replace(
            order_id,
            OrderContent(
                product=invalid_product,
                count=9,
                description="после замены",
                productions=invalid_productions,
            ),
        )
