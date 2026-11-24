"""Product binding: type, side, material and salary."""

from dataclasses import dataclass
from enum import Enum

from backend.new_core.format import Format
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
    """Value object. One binding on a product: kind, side, material and salary."""

    type: BindingType
    side: BindingSide
    material_price: Money
    salary: Money

    def press_format(self, page: Format) -> Format:
        """Returns the imposition target for this binding and page.

        Non-staple bindings keep the page format. Staple doubles one axis:
        the long side of the page is the greater of height and width, or
        height when they are equal; LONG spreads along that axis, SHORT
        along the other.

        :param page: the block page format.

        :return: the format sent to imposition; name matches the page.
        """
        if self.type is not BindingType.STAPLE:
            return page

        if page.height >= page.width:
            long_axis_is_height = True
        else:
            long_axis_is_height = False

        use_long = self.side is BindingSide.LONG
        spread_on_height = (
            long_axis_is_height if use_long else not long_axis_is_height
        )

        if spread_on_height:
            return Format(
                name=page.name,
                height=page.height,
                width=page.width * 2,
            )
        return Format(
            name=page.name,
            height=page.height * 2,
            width=page.width,
        )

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