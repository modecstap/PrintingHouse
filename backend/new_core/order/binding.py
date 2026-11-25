"""Product binding: type, side, material and salary."""

from dataclasses import dataclass
from enum import Enum

from backend.new_core.format import Format
from backend.new_core.order.spread import SpreadFactory
from backend.new_core.values.money import Money


__all__ = ["Binding", "BindingSide", "BindingType"]


class BindingType(Enum):
    """Closed set of binding kinds."""

    STAPLE = 1
    GLUE = 2
    SPIRAL = 3
    HARDCOVER = 4


class BindingSide(Enum):
    """Which page axis the binding follows for staple spreads."""

    SHORT = 1
    LONG = 2


@dataclass(frozen=True, slots=True)
class Binding:
    """Value object. One product binding: kind, side, material and salary."""

    type: BindingType
    side: BindingSide
    material_price: Money
    salary: Money

    def press_format(self, page: Format) -> Format:
        """Returns the imposition target for this binding and page.

        Non-staple bindings keep the page format. Staple returns the spread
        format from ``SpreadFactory``: LONG uses ``by_long``, SHORT uses
        ``by_short``.

        :param page: the block page format.

        :return: the format sent to imposition; name matches the page.
        """
        if self.type is not BindingType.STAPLE:
            return page
        if self.side is BindingSide.LONG:
            return SpreadFactory.by_long(page).format
        return SpreadFactory.by_short(page).format

    def printed_pieces(self, sheet_count: int) -> int:
        """Returns how many press pieces one product needs for a block.

        A piece is one page, or one staple spread when type is STAPLE.
        For staple, an odd sheet count is rounded up to even before halving.

        :param sheet_count: sheets in the block; negatives are not validated.

        :return: pieces to print for the block.
        """
        if self.type is not BindingType.STAPLE:
            return sheet_count

        even = sheet_count if sheet_count % 2 == 0 else sheet_count + 1
        return even // 2
