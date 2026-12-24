"""Builds sheet catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet.repository import SheetRepository
from backend.new_core.materials.sheet.sheet import Sheet, SheetID


__all__ = ["SheetFactory"]


class SheetFactory:
    """Allocates sheet ids and builds sheets."""

    def __init__(self, sheets: SheetRepository) -> None:
        """Initializes this instance.

        :param sheets: the sheets.
        """
        self._sheets = sheets

    def new(self, paper: Paper, sheet_format: Format) -> Sheet:
        """Builds a sheet with a generated id.

        :param paper: the paper.
        :param sheet_format: the sheet format.

        :return: the Sheet result.
        """
        return Sheet(
            id=self._sheets.next_id(),
            paper=paper,
            format=sheet_format,
        )

    @classmethod
    def rehydrate(  # pylint: disable=redefined-builtin
        cls,
        id: SheetID,
        paper: Paper,
        sheet_format: Format,
    ) -> Sheet:
        """Rebuilds a sheet from persisted fields without allocating an id.

        :param id: stored sheet id.
        :param paper: stored paper.
        :param sheet_format: stored format.

        :return: the rehydrated sheet.
        """
        return Sheet(id=id, paper=paper, format=sheet_format)