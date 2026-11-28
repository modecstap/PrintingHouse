"""Builds an imposition from a catalog sheet id."""

from backend.new_core.edges import Edges
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.sheet_repository import SheetRepository
from backend.new_core.order.print_run.imposition import Imposition
from backend.new_core.order.spread import Spread


__all__ = ["ImpositionFactory"]


class ImpositionFactory:
    """Loads a press sheet and lays the spread on it."""

    def __init__(self, sheets: SheetRepository) -> None:
        """Initializes this instance.

        :param sheets: the sheets.
        """
        self._sheets = sheets

    def for_sheet(
            self,
            sheet_id: SheetID,
            spread: Spread,
            edges: Edges,
    ) -> Imposition:
        """Builds an imposition for a catalog sheet.

        :param sheet_id: id of the sheet.
        :param spread: the imposition cell.
        :param edges: the edges.

        :raises SheetNotFound: if the sheet id is missing.
        :raises InvalidInput: if the spread does not fit the sheet.

        :return: the Imposition result.
        """
        return Imposition(
            spread=spread,
            press_sheet=self._sheets.take(sheet_id),
            edges=edges,
        )
