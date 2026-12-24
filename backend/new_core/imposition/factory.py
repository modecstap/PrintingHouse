"""Builds an imposition from a catalog sheet."""

from backend.new_core.edges import Edges
from backend.new_core.errors import InvalidInput
from backend.new_core.materials.sheet import Sheet
from backend.new_core.imposition.imposition import Imposition
from backend.new_core.imposition.spread import Spread


__all__ = ["ImpositionFactory"]


class ImpositionFactory:
    """Lays a spread on a catalog press sheet."""

    @staticmethod
    def for_sheet(
            sheet: Sheet,
            spread: Spread,
            edges: Edges,
    ) -> Imposition:
        """Builds an imposition for a catalog sheet.

        :param sheet: the press sheet from the catalog.
        :param spread: the imposition cell.
        :param edges: the edges.

        :raises InvalidInput: if the spread does not fit the sheet.

        :return: the Imposition result.
        """
        imposition = Imposition(
            spread=spread,
            press_sheet=sheet.id,
            edges=edges,
        )
        if imposition.page_on_count(sheet) <= 0:
            raise InvalidInput(
                subject="Imposition",
                reason=(
                    "на печатный лист влезает "
                    f"{imposition.count(sheet)} целевых листов"
                ),
            )
        return imposition