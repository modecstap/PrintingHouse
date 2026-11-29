"""Press cell: format plus how many block sheets it joins."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format


__all__ = ["Spread", "SpreadFactory"]


@dataclass(frozen=True, slots=True)
class Spread(Format):
    """Value object. One imposition cell: format dimensions and block sheet count."""

    sheet_count: int

    @classmethod
    def from_format(cls, page: Format, sheet_count: int) -> Spread:
        """Builds a spread with the same dimensions as the page format.

        :param page: the block page format.
        :param sheet_count: how many block sheets the cell joins.

        :return: the spread value object.
        """
        return cls(
            name=page.name,
            height=page.height,
            width=page.width,
            sheet_count=sheet_count,
        )

    def __post_init__(self) -> None:
        """Rejects invalid format sides and a cell that joins fewer than one sheet.

        :raises InvalidInput: if format sides are invalid or sheet_count is below 1.
        """
        Format.__post_init__(self)
        if self.sheet_count < 1:
            raise InvalidInput(
                subject="Spread",
                reason=f"число листов меньше 1, листы={self.sheet_count}",
            )


class SpreadFactory:
    """Builds a spread from a page format along the long or short side."""

    @staticmethod
    def by_long(page: Format) -> Spread:
        """Spreads two pages along the long side of the page.

        The long side is the greater of height and width; when equal, height
        is long and width is short. The chosen axis keeps its length; the
        other is doubled. The spread format name matches the page.

        :param page: the block page format.

        :return: the spread for long-side imposition.
        """
        if page.height >= page.width:
            return Spread(
                name=page.name,
                height=page.height,
                width=page.width * 2,
                sheet_count=2,
            )
        return Spread(
            name=page.name,
            height=page.height * 2,
            width=page.width,
            sheet_count=2,
        )

    @staticmethod
    def by_short(page: Format) -> Spread:
        """Spreads two pages along the short side of the page.

        The long side is the greater of height and width; when equal, height
        is long and width is short. The chosen axis keeps its length; the
        other is doubled. The spread format name matches the page.

        :param page: the block page format.

        :return: the spread for short-side imposition.
        """
        if page.height >= page.width:
            return Spread(
                name=page.name,
                height=page.height * 2,
                width=page.width,
                sheet_count=2,
            )
        return Spread(
            name=page.name,
            height=page.height,
            width=page.width * 2,
            sheet_count=2,
        )