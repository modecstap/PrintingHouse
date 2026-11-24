"""Binding press format and printed-piece rules."""

from decimal import Decimal

from backend.new_core.chroma import Chroma, ChromaID
from backend.new_core.edges import Edges, EdgesID
from backend.new_core.format import Format
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    BindingType,
)
from backend.new_core.order.product import Product
from backend.new_core.page_specification import PageSpecification
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent


__all__ = [
    "test_square_page_long_side_is_height_and_short_side_is_width",
    "test_glue_spiral_and_hardcover_keep_sheet_count_and_page_format",
    "test_product_keeps_the_sheet_count_it_was_given",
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


def _page_spec(page: Format) -> PageSpecification:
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
        edges=Edges(id=EdgesID(1), name="", bleeds=0, spacing=0),
    )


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