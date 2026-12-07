"""Product binding: type, side, and catalog ids."""

from abc import ABC
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.imposition import Spread, SpreadFactory
from backend.new_core.materials.glue import GlueID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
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
    """Product binding. Subclasses differ by imposition, side, and priced fields."""

    side: BindingSide

    def press_spread(self, page: Format) -> Spread:
        """Returns the imposition cell for this binding and page.

        Non-staple bindings keep the page format as one block sheet.

        :param page: the block page format.

        :return: the spread sent to imposition.
        """
        return Spread.from_format(page, 1)


@dataclass(frozen=True, slots=True)
class StapleBinding(Binding):
    """Staple binding with spread imposition and catalog ids."""

    type: ClassVar[BindingType] = BindingType.STAPLE

    side: BindingSide
    staple_id: StapleID
    operator_id: StapleOperatorID
    binder_id: StapleBinderID
    staple_count: int

    def __post_init__(self) -> None:
        """Validates staple count.

        :raises InvalidInput: when staple_count is below 1.
        """
        if self.staple_count < 1:
            raise InvalidInput(
                "StapleBinding",
                f"количество скоб меньше 1, количество={self.staple_count}",
            )

    def press_spread(self, page: Format) -> Spread:
        """Returns the staple spread for this side.

        :param page: the block page format.

        :return: the spread from ``SpreadFactory``.
        """
        if self.side is BindingSide.LONG:
            return SpreadFactory.by_long(page)
        return SpreadFactory.by_short(page)


@dataclass(frozen=True, slots=True)
class GlueBinding(Binding):
    """Glue binding with catalog material, operator, and machine ids."""

    type: ClassVar[BindingType] = BindingType.GLUE

    side: BindingSide
    glue_id: GlueID
    operator_id: GlueOperatorID
    binder_id: GlueBinderID


@dataclass(frozen=True, slots=True)
class HardcoverBinding(Binding):
    """Hardcover binding with side and salary only."""

    type: ClassVar[BindingType] = BindingType.HARDCOVER

    side: BindingSide
    salary: Money


@dataclass(frozen=True, slots=True)
class SpiralBinding(Binding):
    """Spiral binding with spring quantity, operator, and machine catalog ids."""

    type: ClassVar[BindingType] = BindingType.SPIRAL

    side: BindingSide
    spring_id: SpringID
    operator_id: SpiralOperatorID
    binder_id: SpiralBinderID
    spring_count: int

    def __post_init__(self) -> None:
        """Validates spring count.

        :raises InvalidInput: when spring_count is below 1.
        """
        if self.spring_count < 1:
            raise InvalidInput(
                "SpiralBinding",
                f"количество пружин меньше 1, количество={self.spring_count}",
            )