"""Sheet catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)

from backend.new_core.store import EntityRepository
from backend.new_core.format import Format
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet.sheet import Sheet, SheetID


__all__ = [
    "SheetIdOccupied",
    "SheetNotFound",
    "SheetInUse",
    "SheetRepository",
]

SheetStoreOperation = Literal["save"]


class SheetIdOccupied(CatalogIdOccupied):
    """Reports that a sheet id is already stored."""

    def __init__(
        self,
        operation: SheetStoreOperation,
        sheet_id: SheetID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param sheet_id: id of the sheet.
        """
        super().__init__(
            f"{operation}: лист уже есть, id={sheet_id.value}",
        )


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



class SheetInUse(StillReferenced):
    """Reports that another row still references this sheet."""

    def __init__(self, sheet_id: SheetID) -> None:
        """Builds the repository error text.

        :param sheet_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: лист используется, id={sheet_id.value}")


class SheetRepository(EntityRepository[Sheet, SheetID], Protocol):
    """Entity repository. Loads sheets by identity."""

    def take(self, sheet_id: SheetID) -> Sheet:
        """Returns the sheet with this id.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: if there is no sheet.
        :raises SheetInUse: if another row still references this sheet.
"""
        ...

    def take_all(self) -> tuple[Sheet, ...]:
        """Returns every stored sheet.
"""
        ...

    def next_id(self) -> SheetID:
        """Returns the next sheet id from the store sequence.
"""
        ...

    def save(self, sheet: Sheet) -> None:
        """Stores the sheet under its id.

        :param sheet:

        :raises SheetIdOccupied: if that id is already stored.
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
        :raises SheetInUse: if another row still references this catalog row.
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