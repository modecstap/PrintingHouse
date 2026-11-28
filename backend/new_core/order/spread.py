"""Press cell: format plus how many block sheets it joins."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format


__all__ = ["Spread", "SpreadFactory"]


@dataclass(frozen=True, slots=True)
class Spread:
    """Value object. One imposition cell: its format and block sheet count."""

    format: Format
    sheet_count: int

    def __post_init__(self) -> None:
        """Rejects a cell that joins fewer than one block sheet.

        :raises InvalidInput: if sheet_count is below 1.
        """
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
                format=Format(
                    name=page.name,
                    height=page.height,
                    width=page.width * 2,
                ),
                sheet_count=2,
            )
        return Spread(
            format=Format(
                name=page.name,
                height=page.height * 2,
                width=page.width,
            ),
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
                format=Format(
                    name=page.name,
                    height=page.height * 2,
                    width=page.width,
                ),
                sheet_count=2,
            )
        return Spread(
            format=Format(
                name=page.name,
                height=page.height,
                width=page.width * 2,
            ),
            sheet_count=2,
        )
