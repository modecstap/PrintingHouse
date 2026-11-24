"""Builds an imposition from a catalog sheet id."""

from backend.new_core.edges import Edges
from backend.new_core.format import Format
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.sheet_repository import SheetRepository
from backend.new_core.order.print_run.imposition import Imposition


__all__ = ["ImpositionFactory"]


class ImpositionFactory:
    """Loads a press sheet and lays the target format on it."""

    def __init__(self, sheets: SheetRepository) -> None:
        """Initializes this instance.

        :param sheets: the sheets.
        """
        self._sheets = sheets

    def for_sheet(
            self,
            sheet_id: SheetID,
            target: Format,
            edges: Edges,
    ) -> Imposition:
        """Builds an imposition for a catalog sheet.

        :param sheet_id: id of the sheet.
        :param target: the target.
        :param edges: the edges.

        :raises SheetNotFound: if the sheet id is missing.
        :raises InvalidInput: if the target does not fit the sheet.

        :return: the Imposition result.
        """
        return Imposition(
            target=target,
            press_sheet=self._sheets.take(sheet_id),
            edges=edges,
        )
