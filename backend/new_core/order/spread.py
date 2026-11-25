"""Staple spread: press format and two block sheets."""

from dataclasses import dataclass

from backend.new_core.format import Format


__all__ = ["Spread", "SpreadFactory"]


@dataclass(frozen=True, slots=True)
class Spread:
    """Value object. One staple press piece: spread format, two block sheets."""

    format: Format

    def sheet_count(self) -> int:
        """Returns how many block sheets one spread covers.

        :return: always two for a staple spread.
        """
        return 2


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
            )
        return Spread(
            format=Format(
                name=page.name,
                height=page.height * 2,
                width=page.width,
            ),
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
            )
        return Spread(
            format=Format(
                name=page.name,
                height=page.height,
                width=page.width * 2,
            ),
        )
