"""Binding press format and printed-piece rules."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.chroma import Chroma, ChromaID
from backend.new_core.edges import Edges, EdgesID
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.materials.spring_repository import SpringNotFound
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    BindingType,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.accountant.accountant import Accountant
from backend.new_core.accountant.cost_report import CostReport
from backend.new_core.accountant.order_report import OrderReport
from backend.new_core.application_services.order import OrderService
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.production import ProductionSetup
from backend.new_core.page_specification import PageSpecification
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.new_core.order.binding_estimate_factory import BindingEstimateFactory
from backend.test.new_core.in_memory_repositories import (
    InMemorySpringRepository,
    InMemoryUnitOfWork,
)
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    _estimate,
    build_run_without_block_operations,
    build_worked_run,
    chroma_zero_zero,
    order_service,
)
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, make_order


__all__ = [
    "test_square_page_long_side_is_height_and_short_side_is_width",
    "test_glue_spiral_and_hardcover_keep_sheet_count_and_page_format",
    "test_product_keeps_the_sheet_count_it_was_given",
    "test_staple_long_side_imposes_296_by_210_spread",
    "test_staple_short_side_imposes_148_by_420_spread",
    "test_bleeds_go_around_the_spread_and_not_across_the_fold",
    "test_spread_that_does_not_fit_is_rejected",
    "test_staple_of_eight_sheets_prints_three_runs",
    "test_staple_of_seven_sheets_prints_three_runs_then_five",
    "test_two_blocks_get_four_spreads_and_one_spread",
    "test_glue_keeps_page_imposition_for_an_odd_block",
    "test_eight_sheets_contribute_sheet_price_over_two_times_four",
    "test_seven_sheets_are_priced_as_four_spreads",
    "test_binding_is_added_once_for_two_blocks",
    "test_binding_material_is_deducted_from_income",
    "test_binding_salary_stays_in_income",
    "test_parts_markup_does_not_change_binding",
    "test_saved_order_report_matches_quote",
    "test_quote_of_seven_sheets_and_count_two_reports_the_staple_run",
    "test_quote_compensates_bobbin_binding_material",
    "test_quote_and_save_reject_strip_shorter_than_binding",
    "test_quote_and_save_reject_missing_spring",
]


def _long_side_pricing() -> tuple[PageSpecification, ProductionSetup, _RunPricingFixtures]:
    run, _, _, _, ctx = build_worked_run(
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
    return run.specification, run.production, ctx


def _long_side_zero_print() -> tuple[PageSpecification, ProductionSetup, _RunPricingFixtures]:
    run, _, _, _, ctx = build_run_without_block_operations(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
    )
    return run.specification, run.production, ctx


def _product_cost_report(order: Order, ctx: _RunPricingFixtures) -> CostReport:
    estimates = tuple(
        _estimate(run, ctx, parts_markup=order.product.parts_markup)
        for run in order.print_runs
    )
    factory = BindingEstimateFactory(InMemorySpringRepository())
    return Accountant().product_cost_report(
        order.product,
        estimates,
        binding_estimate=factory.for_product(order.product),
    )


def _quote_product(
    product: Product,
    productions: dict[PageSpecification, ProductionSetup],
    ctx: _RunPricingFixtures,
    *,
    count: int = 1,
) -> OrderReport:
    service = order_service(InMemoryUnitOfWork(), ctx)
    return service.quote(product, productions, count)


def _zero_binding(
    binding_type: BindingType,
    side: BindingSide = BindingSide.LONG,
) -> Binding:
    zero = Money(Decimal("0"))
    salary = Money(Decimal("0"))
    if binding_type is BindingType.STAPLE:
        return StapleBinding(side=side, material_price=zero, salary=salary)
    if binding_type is BindingType.GLUE:
        return GlueBinding(side=side, material_price=zero, salary=salary)
    if binding_type is BindingType.HARDCOVER:
        return HardcoverBinding(side=side, material_price=zero, salary=salary)
    return SpiralBinding(side=side, spring_id=SpringID(1), salary=salary)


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
            id=ChromaID(1),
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
        or Edges(id=EdgesID(1), name="", bleeds=0, spacing=0),
    )


def _long_side_run() -> tuple[PageSpecification, ProductionSetup]:
    run, _, _, _, _ = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    return run.specification, run.production


def _make_bound_order(
    spec: PageSpecification,
    production: ProductionSetup,
    *,
    sheet_count: int,
    count: int = 1,
    binding: Binding | None = None,
) -> Order:
    product = Product(
        parts_markup=Percent(0),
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
    )


def _second_block_spec(spec: PageSpecification) -> PageSpecification:
    return replace(
        spec,
        chroma=Chroma(
            id=ChromaID(2),
            name="0+0-b",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
    )


def test_square_page_long_side_is_height_and_short_side_is_width():
    """Staple on a square page: LONG doubles width, SHORT doubles height."""
    page = Format(name="square", height=100, width=100)
    long_binding = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    short_binding = _zero_binding(BindingType.STAPLE, BindingSide.SHORT)

    long_side = long_binding.press_format(page)
    assert long_side.width == 200
    assert long_side.height == 100
    assert long_side.name == page.name

    short_side = short_binding.press_format(page)
    assert short_side.width == 100
    assert short_side.height == 200
    assert short_side.name == page.name


def test_glue_spiral_and_hardcover_keep_sheet_count_and_page_format():
    """Non-staple bindings keep sheet count and page format."""
    page = Format(name="a5", height=148, width=210)
    sheet_count = 7

    for binding_type in (
        BindingType.GLUE,
        BindingType.SPIRAL,
        BindingType.HARDCOVER,
    ):
        binding = _zero_binding(binding_type, BindingSide.LONG)
        assert binding.printed_pieces(sheet_count) == sheet_count
        assert binding.press_format(page) == page


def test_product_keeps_the_sheet_count_it_was_given():
    """Stored sheet count is not adjusted; staple methods derive spreads."""
    page = Format(name="a5", height=210, width=148)
    spec = _page_spec(page)
    binding = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )

    assert product.pages[spec] == 7
    assert product.printed_pieces(spec) == 4

    spread = product.press_format(spec)
    assert spread.width == 296
    assert spread.height == 210


def test_staple_long_side_imposes_296_by_210_spread():
    """Long-side staple uses spread imposition count 2, not 4 pages."""
    spec, production = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheet_count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.imposition.target.width == 296
    assert run.imposition.target.height == 210
    assert run.imposition.count() == 2

    plain = _make_bound_order(spec, production, sheet_count=1, binding=None)
    assert plain.print_runs[0].imposition.count() == 4


def test_staple_short_side_imposes_148_by_420_spread():
    """Short-side staple spreads along the short axis."""
    spec, production = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.SHORT)
    order = _make_bound_order(
        spec,
        production,
        sheet_count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.imposition.target.width == 148
    assert run.imposition.target.height == 420
    assert run.imposition.count() == 2


def test_bleeds_go_around_the_spread_and_not_across_the_fold():
    """Bleeds wrap the spread cell; a fold bleed would reject this sheet."""
    edges = Edges(id=EdgesID(2), name="", bleeds=10, spacing=0)
    run, _, _, _, _ = build_worked_run(
        target_width=100,
        target_height=100,
        press_width=220,
        press_height=120,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    spec = replace(run.specification, edges=edges)
    production = run.production
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheet_count=1,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.imposition.count() == 1
    assert run.imposition.target.width == 200
    assert run.imposition.target.height == 100


def test_spread_that_does_not_fit_is_rejected():
    """A spread that does not fit is rejected like an oversized page."""
    spec, production = _long_side_run()
    run_tight, _, _, _, _ = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=200,
        press_height=250,
        with_laminate=False,
        with_cut=False,
        lamination=Lamination.DONT,
        page_needed=1,
    )
    spec = run_tight.specification
    production = run_tight.production
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=staple,
    )
    order = Order(
        id=OrderID(1),
        product=product,
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
    )
    with pytest.raises(InvalidInput):
        order.produce({spec: production})


def test_staple_of_eight_sheets_prints_three_runs():
    """Eight sheets at two spreads per sheet need three press sheets."""
    spec, production = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order = _make_bound_order(
        spec,
        production,
        sheet_count=8,
        binding=staple,
    )
    run = order.print_runs[0]
    assert run.page_needed == 4
    assert run.imposition_count() == 3
    assert order.product.pages[spec] == 8


def test_staple_of_seven_sheets_prints_three_runs_then_five():
    """Seven stored sheets use four spreads; tirage 2 needs five runs."""
    spec, production = _long_side_run()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    order_one = _make_bound_order(
        spec,
        production,
        sheet_count=7,
        count=1,
        binding=staple,
    )
    run = order_one.print_runs[0]
    assert run.page_needed == 4
    assert run.imposition_count() == 3
    assert order_one.product.pages[spec] == 7

    order_two = _make_bound_order(
        spec,
        production,
        sheet_count=7,
        count=2,
        binding=staple,
    )
    assert order_two.print_runs[0].page_needed == 8
    assert order_two.print_runs[0].imposition_count() == 5
    assert order_two.product.pages[spec] == 7

    priced_spec, priced_production, ctx = _long_side_pricing()
    priced_order = _make_bound_order(
        priced_spec,
        priced_production,
        sheet_count=7,
        count=2,
        binding=staple,
    )
    sheet = _estimate(
        priced_order.print_runs[0],
        ctx,
        parts_markup=priced_order.product.parts_markup,
    ).sheet_report()
    base = sheet.material + sheet.startup + sheet.work
    assert sheet.markup == base * Decimal("0.15")


def test_two_blocks_get_four_spreads_and_one_spread():
    """Two blocks share one staple; each block gets its spread count."""
    spec_a, production = _long_side_run()
    spec_b = _second_block_spec(spec_a)
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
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
    )
    assert order.print_runs[0].page_needed == 4
    assert order.print_runs[1].page_needed == 1


def test_glue_keeps_page_imposition_for_an_odd_block():
    """Glue, spiral, and hardcover keep page imposition for seven sheets."""
    spec, production = _long_side_run()
    for binding_type in (
        BindingType.GLUE,
        BindingType.SPIRAL,
        BindingType.HARDCOVER,
    ):
        binding = _zero_binding(binding_type, BindingSide.LONG)
        order = _make_bound_order(
            spec,
            production,
            sheet_count=7,
            binding=binding,
        )
        run = order.print_runs[0]
        assert run.page_needed == 7
        assert run.imposition.target.width == 148
        assert run.imposition.target.height == 210
        assert run.imposition.count() == 4


def test_eight_sheets_contribute_sheet_price_over_two_times_four():
    """Eight staple sheets price four spreads with volume markup on three runs."""
    spec, production, ctx = _long_side_pricing()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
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
    )
    run = order.print_runs[0]
    assert run.imposition.count() == 2
    assert run.imposition_count() == 3

    estimate = _estimate(run, ctx, parts_markup=product.parts_markup)
    sheet = estimate.sheet_report()
    per_piece = estimate.page_report()
    for field in ("material", "startup", "work", "markup"):
        assert getattr(per_piece, field) == getattr(sheet, field) / 2

    product_report = _product_cost_report(order, ctx)
    for field in ("material", "startup", "work", "markup"):
        assert getattr(product_report, field) == getattr(per_piece, field) * 4

    base = sheet.material + sheet.startup + sheet.work
    assert sheet.markup == base * Decimal("0.30")


def test_seven_sheets_are_priced_as_four_spreads():
    """Seven stored sheets contribute the price of four staple spreads."""
    spec, production, ctx = _long_side_pricing()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=staple,
    )
    order = make_order(
        1,
        OrderContent(product=product, count=1, productions={spec: production}),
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
        assert getattr(product_report, field) == getattr(per_piece, field) * 4


def test_binding_is_added_once_for_two_blocks():
    """Binding material and salary apply once for two staple blocks."""
    spec_a, production, ctx = _long_side_zero_print()
    spec_b = _second_block_spec(spec_a)
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("10")),
        salary=Money(Decimal("3")),
    )
    product = Product(
        parts_markup=Percent(0),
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
    )
    report = _product_cost_report(order, ctx)
    assert report.material == Money(Decimal("10"))
    assert report.work == Money(Decimal("3"))
    assert report.startup == Money.zero()
    assert report.markup == Money.zero()


def test_binding_material_is_deducted_from_income():
    """Binding material is in cost price; income is zero at list price 100."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("93")),
        salary=Money(Decimal("0")),
    )
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    report = _quote_product(product, {spec: production}, ctx)
    assert report.product_price == Money(Decimal("100"))
    assert report.income == Money(Decimal("0"))


def test_binding_salary_stays_in_income():
    """Binding salary is work, not cost price; income keeps the full list price."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("0")),
        salary=Money(Decimal("93")),
    )
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    report = _quote_product(product, {spec: production}, ctx)
    assert report.product_price == Money(Decimal("100"))
    assert report.income == Money(Decimal("100"))


def test_parts_markup_does_not_change_binding():
    """Block markup changes press work only; binding stays unmarked before tax."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("93")),
        salary=Money(Decimal("93")),
    )
    product = Product(
        parts_markup=Percent(30),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    order = make_order(
        1,
        OrderContent(product=product, count=1, productions={spec: production}),
    )
    report = _product_cost_report(order, ctx)
    assert report.material == Money(Decimal("93"))
    assert report.work == Money(Decimal("93"))
    assert report.startup == Money.zero()
    assert report.markup == Money.zero()
    assert report.total() == Money(Decimal("186"))

    quoted = _quote_product(product, {spec: production}, ctx)
    assert quoted.product_price == Money(Decimal("200"))
    assert quoted.income == Money(Decimal("100"))


def test_saved_order_report_matches_quote():
    """Saved order report matches quote for staple geometry and impositions."""
    spec, production, ctx = _long_side_zero_print()
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("93")),
        salary=Money(Decimal("93")),
    )
    product = Product(
        parts_markup=Percent(30),
        pages={spec: 1},
        operations=(),
        binding=binding,
    )
    uow = InMemoryUnitOfWork()
    service = order_service(uow, ctx)
    quote = service.quote(product, {spec: production}, count=1)

    order_id = service.save(product, {spec: production}, count=1)
    stored = service.order_report(order_id)

    assert stored.product_price == quote.product_price
    assert stored.order_price == quote.order_price
    assert stored.income == quote.income
    assert stored.impositions == quote.impositions
    assert stored.impositions == (2,)

    plain = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
    )
    plain_quote = service.quote(plain, {spec: production}, count=1)
    assert plain_quote.impositions == (4,)


def test_quote_of_seven_sheets_and_count_two_reports_the_staple_run():
    """Seven sheets at count 2 report spread impositions, not page counts."""
    spec, production, ctx = _long_side_zero_print()
    staple = _zero_binding(BindingType.STAPLE, BindingSide.LONG)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=staple,
    )
    report = _quote_product(product, {spec: production}, ctx, count=2)
    assert report.impositions == (2,)


def test_quote_compensates_bobbin_binding_material() -> None:
    """Bobbin material 21 is grossed up like staple material."""
    spec, production, ctx = _long_side_zero_print()
    springs = InMemorySpringRepository()
    spring_id = springs.add("бабина", Money(Decimal(100)), SpringKind.BOBBIN, None)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.LONG,
            spring_id=spring_id,
            salary=Money.zero(),
        ),
    )
    service = order_service(InMemoryUnitOfWork(), ctx, springs=springs)
    report = service.quote(product, {spec: production}, count=1)
    assert report.product_price == Money(Decimal("22.58"))
    assert report.income == Money.zero()


def test_quote_and_save_reject_strip_shorter_than_binding() -> None:
    """Quote and save reject a 100 mm strip on a 148 mm binding; save stores nothing."""
    spec, production, ctx = _long_side_zero_print()
    springs = InMemorySpringRepository()
    spring_id = springs.add(
        "полоска", Money(Decimal(40)), SpringKind.STRIP, 100
    )
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.SHORT,
            spring_id=spring_id,
            salary=Money.zero(),
        ),
    )
    uow = InMemoryUnitOfWork()
    service = order_service(uow, ctx, springs=springs)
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
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.LONG,
            spring_id=SpringID(99),
            salary=Money.zero(),
        ),
    )
    service = order_service(InMemoryUnitOfWork(), ctx)
    with pytest.raises(SpringNotFound):
        service.quote(product, {spec: production}, count=1)
    with pytest.raises(SpringNotFound):
        service.save(product, {spec: production}, count=1)
    assert service.get_orders(10) == ()