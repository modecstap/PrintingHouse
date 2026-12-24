from collections.abc import Mapping
"""Binding press format and printed-piece rules."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.glue import GlueID
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.materials.spring import SpringNotFound
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.product import (
    Binding,
    BindingSide,
    BindingType,
    GlueBinding,
    HardcoverBinding,
    Lamination,
    PageSpecification,
    Product,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.imposition import SpreadFactory
from backend.new_core.pricing import Accountant, CostReport, OrderReport
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.operations import PageOperations
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import (
    InMemorySpringRepository,
    InMemoryOrderRepository,
    InMemorySheetRepository,
)
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    _estimate,
    binding_estimate_factory,
    build_run_without_block_operations,
    build_worked_run,
    chroma_zero_zero,
    order_service,
    page_operations_from_run,
)
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, make_order


__all__ = [
    "test_glue_keeps_sheet_count_and_page_format",
    "test_spiral_keeps_sheet_count_and_page_format",
    "test_hardcover_keeps_sheet_count_and_page_format",
    "test_product_keeps_the_sheet_count_it_was_given",
    "test_staple_long_side_imposes_count_two_not_four",
    "test_bleeds_go_around_the_spread_and_not_across_the_fold",
    "test_spread_that_does_not_fit_is_rejected",
    "test_staple_of_eight_sheets_prints_three_runs",
    "test_staple_of_seven_sheets_prints_three_runs_then_five",
    "test_staple_of_seven_sheets_and_count_two_prints_five_runs",
    "test_two_blocks_get_eight_sheets_and_two_sheets",
    "test_glue_keeps_page_imposition_for_an_odd_block",
    "test_spiral_keeps_page_imposition_for_an_odd_block",
    "test_hardcover_keeps_page_imposition_for_an_odd_block",
    "test_eight_sheets_contribute_sheet_price_over_two_times_four",
    "test_seven_sheets_are_priced_as_eight_block_sheets",
    "test_binding_is_added_once_for_two_blocks",
    "test_binding_material_is_deducted_from_income",
    "test_binding_salary_zeroes_income",
    "test_binding_markup_applies_only_to_binding_slice",
    "test_parts_markup_does_not_change_binding",
    "test_saved_order_report_matches_quote",
    "test_quote_compensates_bobbin_binding_material",
    "test_quote_and_save_reject_strip_shorter_than_binding",
    "test_quote_and_save_reject_missing_spring",
]


def _long_side_pricing() -> tuple[PageSpecification, PageOperations, _RunPricingFixtures]:
    run, _, _, _, ctx, spec = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
        press_price=1000,
        printer_startup=0,
        press_salary=0,
        chroma=chroma_zero_zero(),
        with_laminate=False,
        with_cut=False,
    )
    return spec, page_operations_from_run(run), ctx


def _long_side_zero_print() -> tuple[PageSpecification, PageOperations, _RunPricingFixtures]:
    run, _, _, _, ctx, spec = build_run_without_block_operations(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
    )
    return spec, page_operations_from_run(run), ctx


def _product_cost_report(
    order: Order,
    ctx: _RunPricingFixtures,
    *,
    binding_factory=None,
) -> CostReport:
    estimates = tuple(
        _estimate(run, ctx, parts_markup=order.product.parts_markup)
        for run in order.print_runs
    )
    factory = binding_factory or binding_estimate_factory()
    return Accountant().product_cost_report(
        order.product,
        estimates,
        binding_estimate=factory.for_product(order.product, order.count),
    )


def _quote_product(
    product: Product,
    productions: dict[PageSpecification, PageOperations],
    ctx: _RunPricingFixtures,
    *,
    count: int = 1,
    binding_factory=None,
    springs: InMemorySpringRepository | None = None,
) -> OrderReport:
    service = order_service(
        InMemoryOrderRepository(),
        ctx,
        springs=springs,
        binding_factory=binding_factory,
    )
    return service.quote(product, productions, count)


def _zero_binding(
    binding_type: BindingType,
    side: BindingSide = BindingSide.LONG,
) -> Binding:
    if binding_type is BindingType.STAPLE:
        return StapleBinding(
            side=side,
            staple_id=StapleID(0),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=1,
        )
    if binding_type is BindingType.GLUE:
        return GlueBinding(
            side=side,
            glue_id=GlueID(0),
            operator_id=GlueOperatorID(0),
            binder_id=GlueBinderID(0),
        )
    if binding_type is BindingType.HARDCOVER:
        return HardcoverBinding(side=side, salary=Money.zero())
    return SpiralBinding(
        side=side,
        spring_id=SpringID(0),
        operator_id=SpiralOperatorID(0),
        binder_id=SpiralBinderID(0),
        spring_count=1,
    )


def _page_spec(
    page: Format,
    *,
    edges: Edges | None = None,
) -> PageSpecification:
    return PageSpecification(
        target=page,
        paper_type=PaperType("offset"),
        paper_density=PaperDensity(80),
        chroma=Chroma(
            name="0+0",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
        lamination=Lamination.DONT,
        film_id=None,
        die_cut=False,
        edges=edges
        or Edges(name="", bleeds=0, spacing=0),
    )


def _long_side_run() -> tuple[PageSpecification, PageOperations, Mapping[SheetID, Sheet]]:
    run, _, _, _, ctx, spec = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    return spec, page_operations_from_run(run), ctx.sheets


def _sheet_for_run(run: PrintRun, sheets: Mapping[SheetID, Sheet]) -> Sheet:
    return sheets[run.imposition.press_sheet]


def _make_bound_order(
    spec: PageSpecification,
    production: PageOperations,
    *,
    sheets: Mapping[SheetID, Sheet],
    sheet_count: int,
    count: int = 1,
    binding: Binding | None = None,
) -> Order:
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: sheet_count},
        operations=(),
        binding=binding,
    )
    return make_order(
        1,
        OrderContent(
            product=product,
            count=count,
            productions={spec: production},
        ),
        sheets=sheets,
    )


def _second_block_spec(spec: PageSpecification) -> PageSpecification:
    return replace(
        spec,
        chroma=Chroma(
            name="0+0-b",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
    )


def test_glue_keeps_sheet_count_and_page_format():
    """Glue binding keeps sheet count and page format."""
    page = Format(name="a5", height=148, width=210)
    spec = _page_spec(page)
    binding = _zero_binding(BindingType.GLUE, BindingSide.LONG)
    spread = binding.press_spread(page)
    assert spread.name == page.name
    assert spread.height == page.height
    assert spread.width == page.width
    assert spread.sheet_count == 1
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )
    assert product.printed_pieces(spec) == 7


def test_spiral_keeps_sheet_count_and_page_format():
    """Spiral binding keeps sheet count and page format."""
    page = Format(name="a5", height=148, width=210)
    spec = _page_spec(page)
    binding = _zero_binding(BindingType.SPIRAL, BindingSide.LONG)
    spread = binding.press_spread(page)
    assert spread.name == page.name
    assert spread.height == page.height
    assert spread.width == page.width
    assert spread.sheet_count == 1
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )
    assert product.printed_pieces(spec) == 7


def test_hardcover_keeps_sheet_count_and_page_format():
    """Hardcover binding keeps sheet count and page format."""
    page = Format(name="a5", height=148, width=210)
    spec = _page_spec(page)
    binding = _zero_binding(BindingType.HARDCOVER, BindingSide.LONG)
    spread = binding.press_spread(page)
    assert spread.name == page.name
    assert spread.height == page.height
    assert spread.width == page.width
    assert spread.sheet_count == 1
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )
    assert product.printed_pieces(spec) == 7


def test_product_keeps_the_sheet_count_it_was_given():
    """Stored sheet count is not adjusted; staple methods derive spreads."""
    page = Format(name="a5", height=210, width=148)
    spec = _page_spec(page)
    binding = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )

    assert product.pages[spec] == 7
    assert product.printed_pieces(spec) == 8


def test_staple_long_side_imposes_count_two_not_four():
    """Long-side staple uses spread imposition count 2, not 4 pages."""
    spec, production, sheets = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    spread = staple.press_spread(spec.target)
    expected = SpreadFactory.by_long(spec.target)
    assert spread.width == expected.width
    assert spread.height == expected.height
    assert spread.sheet_count == 2
    assert run.imposition.count(_sheet_for_run(run, sheets)) == 2
    assert run.page_needed == 2

    plain = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=1,
        binding=None,
    )
    assert plain.print_runs[0].imposition.count(_sheet_for_run(plain.print_runs[0], sheets)) == 4


def test_bleeds_go_around_the_spread_and_not_across_the_fold():
    """Bleeds wrap the spread cell; a fold bleed would reject this sheet."""
    edges = Edges(name="", bleeds=10, spacing=0)
    run, _, _, _, ctx, spec = build_worked_run(
        target_width=100,
        target_height=100,
        press_width=220,
        press_height=120,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    spec = replace(spec, edges=edges)
    production = page_operations_from_run(run)
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=ctx.sheets,
        sheet_count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.imposition.count(_sheet_for_run(run, ctx.sheets)) == 1


def test_spread_that_does_not_fit_is_rejected():
    """A spread that does not fit is rejected like an oversized page."""
    spec, production, sheets = _long_side_run()
    run_tight, _, _, _, ctx, tight_spec = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=200,
        press_height=250,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={tight_spec: 1},
        operations=(),
        binding=staple,
    )
    with pytest.raises(InvalidInput):
        _quote_product(
            product,
            {tight_spec: page_operations_from_run(run_tight)},
            ctx,
        )


def test_staple_of_eight_sheets_prints_three_runs():
    """Eight sheets at two spreads per sheet need three press sheets."""
    spec, production, sheets = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=8,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.page_needed == 8
    assert run.imposition_count(_sheet_for_run(run, sheets)) == 3
    assert order.product.pages[spec] == 8


def test_staple_of_seven_sheets_prints_three_runs_then_five():
    """Seven stored sheets round to eight block sheets at tirage 1."""
    spec, production, sheets = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=7,
        count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.page_needed == 8
    assert run.imposition_count(_sheet_for_run(run, sheets)) == 3
    assert order.product.pages[spec] == 7


def test_staple_of_seven_sheets_and_count_two_prints_five_runs():
    """Seven sheets at tirage 2 need sixteen pages and five press sheets."""
    spec, production, sheets = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=7,
        count=2,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.page_needed == 16
    assert run.imposition_count(_sheet_for_run(run, sheets)) == 5
    assert order.product.pages[spec] == 7


def test_two_blocks_get_eight_sheets_and_two_sheets():
    """Two blocks share one staple; each block rounds sheets to the spread."""
    spec_a, production, sheets = _long_side_run()
    spec_b = _second_block_spec(spec_a)
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec_a: 7, spec_b: 1},
        operations=(),
        binding=staple,
    )
    order = make_order(
        1,
        OrderContent(
            product=product,
            count=1,
            productions={spec_a: production, spec_b: production},
        ),
        sheets=sheets,
    )
    assert order.print_runs[0].page_needed == 8
    assert order.print_runs[1].page_needed == 2


def test_glue_keeps_page_imposition_for_an_odd_block():
    """Glue binding keeps page imposition for seven sheets."""
    spec, production, sheets = _long_side_run()
    binding = _zero_binding(BindingType.GLUE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=7,
        binding=binding,
    )
    run = order.print_runs[0]
    assert run.page_needed == 7
    assert run.imposition.spread.width == 148
    assert run.imposition.spread.height == 210
    assert run.imposition.spread.sheet_count == 1
    assert run.imposition.count(_sheet_for_run(run, sheets)) == 4


def test_spiral_keeps_page_imposition_for_an_odd_block():
    """Spiral binding keeps page imposition for seven sheets."""
    spec, production, sheets = _long_side_run()
    binding = _zero_binding(BindingType.SPIRAL, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=7,
        binding=binding,
    )
    run = order.print_runs[0]
    assert run.page_needed == 7
    assert run.imposition.spread.width == 148
    assert run.imposition.spread.height == 210
    assert run.imposition.spread.sheet_count == 1
    assert run.imposition.count(_sheet_for_run(run, sheets)) == 4


def test_hardcover_keeps_page_imposition_for_an_odd_block():
    """Hardcover binding keeps page imposition for seven sheets."""
    spec, production, sheets = _long_side_run()
    binding = _zero_binding(BindingType.HARDCOVER, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheets=sheets,
        sheet_count=7,
        binding=binding,
    )
    run = order.print_runs[0]
    assert run.page_needed == 7
    assert run.imposition.spread.width == 148
    assert run.imposition.spread.height == 210
    assert run.imposition.spread.sheet_count == 1
    assert run.imposition.count(_sheet_for_run(run, sheets)) == 4


def test_eight_sheets_contribute_sheet_price_over_two_times_four():
    """Eight staple sheets price four spreads per page with no block markup."""
    spec, production, ctx = _long_side_pricing()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 8},
        operations=(),
        binding=staple,
    )
    order = make_order(
        1,
        OrderContent(
            product=product,
            count=1,
            productions={spec: production},
        ),
        sheets=ctx.sheets,
    )
    run = order.print_runs[0]
    assert run.imposition.count(_sheet_for_run(run, ctx.sheets)) == 2
    assert run.imposition_count(_sheet_for_run(run, ctx.sheets)) == 3

    estimate = _estimate(run, ctx, parts_markup=product.parts_markup)
    sheet = estimate.sheet_report()
    per_piece = estimate.page_report()
    for field in ("material", "startup", "work", "markup"):
        assert getattr(per_piece, field) == getattr(sheet, field) / 4

    product_report = _product_cost_report(order, ctx)
    for field in ("material", "startup", "work", "markup"):
        assert getattr(product_report, field) == getattr(per_piece, field) * 8

    assert sheet.markup == Money.zero()


def test_seven_sheets_are_priced_as_eight_block_sheets():
    """Seven stored sheets contribute the price of eight staple block sheets."""
    spec, production, ctx = _long_side_pricing()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=staple,
    )
    order = make_order(
        1,
        OrderContent(product=product, count=1, productions={spec: production}),
        sheets=ctx.sheets,
    )
    assert order.product.pages[spec] == 7

    estimate = _estimate(
        order.print_runs[0],
        ctx,
        parts_markup=product.parts_markup,
    )
    per_piece = estimate.page_report()
    product_report = _product_cost_report(order, ctx)
    for field in ("material", "startup", "work", "markup"):
        assert getattr(product_report, field) == getattr(per_piece, field) * 8


def test_binding_is_added_once_for_two_blocks():
    """Binding material and salary apply once for two staple blocks."""
    spec_a, production, ctx = _long_side_zero_print()
    spec_b = _second_block_spec(spec_a)
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec_a: 7, spec_b: 1},
        operations=(),
        binding=binding,
    )
    order = make_order(
        1,
        OrderContent(
            product=product,
            count=1,
            productions={spec_a: production, spec_b: production},
        ),
        sheets=ctx.sheets,
    )
    factory = binding_estimate_factory(
        staple_price=Money(Decimal("10")),
        staple_operator_salary=Money(Decimal("3")),
    )
    report = _product_cost_report(order, ctx, binding_factory=factory)
    assert report.material == Money(Decimal("10"))
    assert report.work == Money(Decimal("3"))
    assert report.startup == Money.zero()
    assert report.markup == Money.zero()


def test_binding_material_is_deducted_from_income():
    """Binding material is in cost price; gross-up leaves income at zero."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    factory = binding_estimate_factory(staple_price=Money(Decimal("93")))
    report = _quote_product(
        product, {spec: production}, ctx, binding_factory=factory
    )
    assert report.product_price == Money(Decimal("100"))
    assert report.income == Money(Decimal("0"))


def test_binding_salary_zeroes_income():
    """Binding salary is production cost; income is zero after tax compensation."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    factory = binding_estimate_factory(staple_operator_salary=Money(Decimal("93")))
    report = _quote_product(
        product, {spec: production}, ctx, binding_factory=factory
    )
    assert report.product_price == Money(Decimal("100"))
    assert report.income == Money.zero()


def test_binding_markup_applies_only_to_binding_slice():
    """Binding markup raises markup line; material and work stay the same."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    base_product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    marked_product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(25),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    factory = binding_estimate_factory(
        staple_price=Money(Decimal("93")),
        staple_operator_salary=Money(Decimal("93")),
    )
    base_order = make_order(
        1,
        OrderContent(product=base_product, count=1, productions={spec: production}),
        sheets=ctx.sheets,
    )
    marked_order = make_order(
        2,
        OrderContent(product=marked_product, count=1, productions={spec: production}),
        sheets=ctx.sheets,
    )
    base_report = _product_cost_report(base_order, ctx, binding_factory=factory)
    marked_report = _product_cost_report(
        marked_order, ctx, binding_factory=factory,
    )
    assert base_report.markup == Money.zero()
    assert marked_report.material == base_report.material
    assert marked_report.work == base_report.work
    assert marked_report.markup == Money(Decimal("46.5"))
    assert marked_report.total() == Money(Decimal("232.5"))


def test_parts_markup_does_not_change_binding():
    """Block markup changes press work only; binding stays unmarked before tax."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    product = Product(
        parts_markup=Percent(30),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    factory = binding_estimate_factory(
        staple_price=Money(Decimal("93")),
        staple_operator_salary=Money(Decimal("93")),
    )
    order = make_order(
        1,
        OrderContent(product=product, count=1, productions={spec: production}),
        sheets=ctx.sheets,
    )
    report = _product_cost_report(order, ctx, binding_factory=factory)
    assert report.material == Money(Decimal("93"))
    assert report.work == Money(Decimal("93"))
    assert report.startup == Money.zero()
    assert report.markup == Money.zero()
    assert report.total() == Money(Decimal("186"))

    quoted = _quote_product(
        product, {spec: production}, ctx, binding_factory=factory
    )
    assert quoted.product_price == Money(Decimal("200"))
    assert quoted.income == Money.zero()


def test_saved_order_report_matches_quote():
    """Saved order report matches quote for staple geometry and impositions."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=1,
    )
    product = Product(
        parts_markup=Percent(30),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    factory = binding_estimate_factory(
        staple_price=Money(Decimal("93")),
        staple_operator_salary=Money(Decimal("93")),
    )
    orders = InMemoryOrderRepository()
    service = order_service(orders, ctx, binding_factory=factory)
    quote = service.quote(product, {spec: production}, count=1)

    order_id = service.save(product, {spec: production}, count=1)
    stored = service.order_report(order_id)

    assert stored.product_price == quote.product_price
    assert stored.order_price == quote.order_price
    assert stored.income == quote.income
    assert stored.impositions == quote.impositions
    assert stored.product_price == Money(Decimal("200.00"))
    assert stored.order_price == Money(Decimal("200.00"))
    assert stored.income == Money.zero()
    assert stored.impositions == (4,)


def test_quote_compensates_bobbin_binding_material() -> None:
    """Bobbin material 21 is grossed up like staple material."""
    spec, production, ctx = _long_side_zero_print()
    springs = InMemorySpringRepository()
    spring = SpringFactory(springs).create(
        "бабина",
        Money(Decimal(100)),
        SpringKind.BOBBIN,
        None,
        9,
    )
    springs.save(spring)
    spring_id = spring.id
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.LONG,
            spring_id=spring_id,
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=1,
        ),
    )
    service = order_service(
        InMemoryOrderRepository(),
        ctx,
        springs=springs,
        binding_factory=binding_estimate_factory(springs=springs),
    )
    report = service.quote(product, {spec: production}, count=1)
    assert report.product_price == Money(Decimal("22.58"))
    assert report.income == Money.zero()


def test_quote_and_save_reject_strip_shorter_than_binding() -> None:
    """Quote and save reject a 100 mm strip on a 148 mm binding; save stores nothing."""
    spec, production, ctx = _long_side_zero_print()
    springs = InMemorySpringRepository()
    spring = SpringFactory(springs).create(
        "полоска",
        Money(Decimal(40)),
        SpringKind.STRIP,
        100,
        9,
    )
    springs.save(spring)
    spring_id = spring.id
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.SHORT,
            spring_id=spring_id,
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=1,
        ),
    )
    orders = InMemoryOrderRepository()
    service = order_service(
        orders,
        ctx,
        springs=springs,
        binding_factory=binding_estimate_factory(springs=springs),
    )
    with pytest.raises(InvalidInput):
        service.quote(product, {spec: production}, count=1)
    with pytest.raises(InvalidInput):
        service.save(product, {spec: production}, count=1)
    assert service.get_orders(10) == ()


def test_quote_and_save_reject_missing_spring() -> None:
    """Quote and save raise SpringNotFound for an unknown spring_id."""
    spec, production, ctx = _long_side_zero_print()
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.LONG,
            spring_id=SpringID(99),
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=1,
        ),
    )
    service = order_service(
        InMemoryOrderRepository(),
        ctx,
        binding_factory=binding_estimate_factory(),
    )
    with pytest.raises(SpringNotFound):
        service.quote(product, {spec: production}, count=1)
    with pytest.raises(SpringNotFound):
        service.save(product, {spec: production}, count=1)
    assert service.get_orders(10) == ()