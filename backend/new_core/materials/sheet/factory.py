"""Builds sheet catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet.repository import SheetRepository
from backend.new_core.materials.sheet.sheet import Sheet


__all__ = ["SheetFactory"]


class SheetFactory:
    """Allocates sheet ids and builds sheets."""

    def __init__(self, sheets: SheetRepository) -> None:
        """Initializes this instance.

        :param sheets: the sheets.
        """
        self._sheets = sheets

    def create(self, paper: Paper, sheet_format: Format) -> Sheet:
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