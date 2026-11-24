"""Binding press format and printed-piece rules."""

from decimal import Decimal

from backend.new_core.format import Format
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    BindingType,
)
from backend.new_core.values.money import Money


__all__ = [
    "test_square_page_long_side_is_height_and_short_side_is_width",
    "test_glue_spiral_and_hardcover_keep_sheet_count_and_page_format",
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