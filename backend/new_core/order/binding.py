"""Product binding: type, side, and salary."""

from abc import ABC
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from backend.new_core.format import Format
from backend.new_core.materials.spring import SpringID
from backend.new_core.order.spread import SpreadFactory
from backend.new_core.values.money import Money


__all__ = [
    "Binding",
    "BindingSide",
    "BindingType",
    "StapleBinding",
    "GlueBinding",
    "SpiralBinding",
    "HardcoverBinding",
]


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

    def length_mm(self, page: Format) -> int:
        """Returns the page edge length along this binding side in millimeters.

        LONG uses the longer page side; when width and height are equal, height
        is long. SHORT uses the other side; when equal, width is short.

        :param page: the block page format.

        :return: binding edge length in millimeters.
        """
        if page.height >= page.width:
            long_side, short_side = page.height, page.width
        else:
            long_side, short_side = page.width, page.height
        if self is BindingSide.LONG:
            return long_side
        return short_side


class Binding(ABC):
    """Product binding. Subclasses differ by imposition, side, and salary."""

    side: BindingSide
    salary: Money

    def press_format(self, page: Format) -> Format:
        """Returns the imposition target for this binding and page.

        Non-staple bindings keep the page format.

        :param page: the block page format.

        :return: the format sent to imposition.
        """
        return page

    def printed_pieces(self, sheet_count: int) -> int:
        """Returns how many press pieces one product needs for a block.

        A piece is one page unless a subclass changes staple spread rules.

        :param sheet_count: sheets in the block; negatives are not validated.

        :return: pieces to print for the block.
        """
        return sheet_count


@dataclass(frozen=True, slots=True)
class StapleBinding(Binding):
    """Staple binding with spread imposition and a fixed material price."""

    type: ClassVar[BindingType] = BindingType.STAPLE

    side: BindingSide
    material_price: Money
    salary: Money

    def press_format(self, page: Format) -> Format:
        """Returns the staple spread format for this side.

        :param page: the block page format.

        :return: the spread format from ``SpreadFactory``.
        """
        if self.side is BindingSide.LONG:
            return SpreadFactory.by_long(page).format
        return SpreadFactory.by_short(page).format

    def printed_pieces(self, sheet_count: int) -> int:
        """Returns spread count; odd sheet counts round up to even first.

        :param sheet_count: sheets in the block.

        :return: staple spread pieces for the block.
        """
        even = sheet_count if sheet_count % 2 == 0 else sheet_count + 1
        return even // 2


@dataclass(frozen=True, slots=True)
class GlueBinding(Binding):
    """Glue binding with a fixed material price."""

    type: ClassVar[BindingType] = BindingType.GLUE

    side: BindingSide
    material_price: Money
    salary: Money


@dataclass(frozen=True, slots=True)
class HardcoverBinding(Binding):
    """Hardcover binding with a fixed material price."""

    type: ClassVar[BindingType] = BindingType.HARDCOVER

    side: BindingSide
    material_price: Money
    salary: Money


@dataclass(frozen=True, slots=True)
class SpiralBinding(Binding):
    """Spiral binding with a catalog spring id."""

    type: ClassVar[BindingType] = BindingType.SPIRAL

    side: BindingSide
    spring_id: SpringID
    salary: Money