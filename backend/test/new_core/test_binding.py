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
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    BindingType,
)
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.production import ProductionSetup
from backend.new_core.page_specification import PageSpecification
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.test_print_run import build_worked_run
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
]


def _zero_binding(
    binding_type: BindingType,
    side: BindingSide = BindingSide.LONG,
) -> Binding:
    return Binding(
        type=binding_type,
        side=side,
        material_price=Money(Decimal("0")),
        salary=Money(Decimal("0")),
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