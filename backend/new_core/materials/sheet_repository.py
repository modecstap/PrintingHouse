"""Sheet catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import CatalogNotFound, CatalogStoreOperation

from backend.new_core.catalog.store import EntityRepository
from backend.new_core.format import Format
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet import Sheet, SheetID


__all__ = ["SheetNotFound", "SheetRepository"]



class SheetNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        sheet_id: SheetID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param sheet_id: id of the row.
        """
        super().__init__(f"{operation}: листа нет, id={sheet_id.value}")

class SheetRepository(EntityRepository[Sheet, SheetID], Protocol):
    """Entity repository. Loads sheets by identity. The store assigns that id on add."""

    def take(self, sheet_id: SheetID) -> Sheet:
        """Returns the sheet with this id.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: if there is no sheet.
"""
        ...

    def take_all(self) -> tuple[Sheet, ...]:
        """Returns every stored sheet.
"""
        ...

    def add(self, paper: Paper, sheet_format: Format) -> SheetID:
        """Inserts this sheet; the store assigns the id.

        :param paper: the paper.
        :param sheet_format: the sheet format.
"""
        ...

    def replace(self, sheet: Sheet) -> None:
        """Overwrites non-id fields of an existing sheet.

        :param sheet:

        :raises SheetNotFound: if there is no sheet with this id.
        """
        ...

    def delete(self, sheet_id: SheetID) -> None:
        """Removes the sheet with this id.

        :param sheet_id:

        :raises SheetNotFound: if there is no sheet.
        """
        ...

    def distinct_paper_types(self) -> tuple[str, ...]:
        """Returns unique paper type names across stored sheets.
"""
        ...

    def distinct_paper_densities(self) -> tuple[int, ...]:
        """Returns unique paper densities across stored sheets.
"""
        ...
