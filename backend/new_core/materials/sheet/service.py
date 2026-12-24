"""Sheet entity catalog use cases."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet.factory import SheetFactory
from backend.new_core.materials.sheet.repository import SheetRepository
from backend.new_core.materials.sheet.sheet import Sheet, SheetID


__all__ = ["SheetCatalog"]


class SheetCatalog:
    """Loads and edits sheets."""

    def __init__(
        self,
        sheets: SheetRepository,
        sheet_factory: SheetFactory,
    ) -> None:
        """Remembers the sheet store.

        :param sheets: the sheets.
        :param sheet_factory: the sheet factory.
        """
        self._sheets = sheets
        self._sheet_factory = sheet_factory

    def sheets(self) -> tuple[Sheet, ...]:
        """Returns every stored sheet.

        :return: the tuple[Sheet, ...] result.
        """
        return self._sheets.take_all()

    def sheet(self, sheet_id: SheetID) -> Sheet:
        """Returns one sheet.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: if there is no sheet.

        :return: the Sheet result.
        """
        return self._sheets.take(sheet_id)

    def create_sheet(self, paper: Paper, sheet_format: Format) -> SheetID:
        """Inserts a new sheet under an id from the factory.

        :param paper: the paper.
        :param sheet_format: the sheet format.

        :return: the SheetID result.
        """
        sheet = self._sheet_factory.new(paper, sheet_format)
        self._sheets.save(sheet)
        return sheet.id

    def replace_sheet(
        self,
        sheet_id: SheetID,
        paper: Paper,
        sheet_format: Format,
    ) -> None:
        """Overwrites non-id fields of an existing sheet after take.

        :param sheet_id: id of the sheet to update.
        :param paper: new paper grade.
        :param sheet_format: new press sheet size.

        :raises SheetNotFound: if there is no sheet with this id.
        """
        entity = self._sheets.take(sheet_id)
        entity.replace(paper, sheet_format)
        self._sheets.replace(entity)

    def delete_sheet(self, sheet_id: SheetID) -> None:
        """Removes a sheet.

        :param sheet_id:

        :raises SheetNotFound: if there is no sheet.
        :raises SheetInUse: if another row still references this sheet.
        """
        self._sheets.delete(sheet_id)

    def paper_types(self) -> tuple[str, ...]:
        """Returns unique paper type names from stored sheets.

        :return: the tuple[str, ...] result.
        """
        return self._sheets.distinct_paper_types()

    def paper_densities(self) -> tuple[int, ...]:
        """Returns unique paper densities from stored sheets.

        :return: the tuple[int, ...] result.
        """
        return self._sheets.distinct_paper_densities()