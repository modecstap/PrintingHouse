"""Print color mode: catalog row with CMYK fill percents."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from backend.new_core.catalog.value import ValueObject
from backend.new_core.errors import InvalidInput
from backend.new_core.format.format import Format
from backend.new_core.values.percent import Percent


__all__ = [
    "Chroma",
]

A4 = 297 * 210


@dataclass(frozen=True, slots=True)
class Chroma(ValueObject):
    """Value Object. Name and CMYK fill percents."""

    name: str
    cyan: Percent
    magenta: Percent
    yellow: Percent
    black: Percent

    def __post_init__(self) -> None:
        """Rejects negative fill percents.

        :raises InvalidInput: if any CMYK fill is below zero. All failures
        are reported together.
        """
        reasons: list[str] = []
        if self.cyan.value < 0:
            reasons.append(f"C меньше 0, C={self.cyan.value}%")
        if self.magenta.value < 0:
            reasons.append(f"M меньше 0, M={self.magenta.value}%")
        if self.yellow.value < 0:
            reasons.append(f"Y меньше 0, Y={self.yellow.value}%")
        if self.black.value < 0:
            reasons.append(f"K меньше 0, K={self.black.value}%")
        if reasons:
            raise InvalidInput(
                subject="Chroma",
                reason=reasons,
            )

    def consumed_sheets(
        self,
        sheet_format: Format,
    ) -> tuple[Decimal, Decimal, Decimal, Decimal]:
        """Returns cyan, magenta, yellow, and black ink shares per press sheet.

        Each share is the channel fraction times the sheet area divided by A4.

        :param sheet_format: press sheet size, in millimeters.

        :return: cyan, magenta, yellow, and black shares, compared with A4.
        """
        area_ratio = Decimal(sheet_format.space()) / Decimal(A4)
        return (
            self.cyan.percent() * area_ratio,
            self.magenta.percent() * area_ratio,
            self.yellow.percent() * area_ratio,
            self.black.percent() * area_ratio,
        )
