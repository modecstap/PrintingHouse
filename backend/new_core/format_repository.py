"""Format catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
)

from backend.new_core.catalog.store import ValueCatalog
from backend.new_core.format import Format


__all__ = ["FormatNotFound", "FormatRepository", "FormatTripleExists"]


class FormatTripleExists(CatalogIdOccupied):
    """Reports that this name, height, and width triple is already stored."""

    def __init__(self, format: Format) -> None:
        """Builds the repository error text.

        :param format: the occupied format value.
        """
        super().__init__(
            f"add: формат уже есть, name={format.name}, "
            f"height={format.height}, width={format.width}",
        )


class FormatNotFound(CatalogNotFound):
    """Reports that there is no catalog row matching this format."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        format: Format,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param format: the missing format value.
        """
        super().__init__(
            f"{operation}: формата нет, name={format.name}, "
            f"height={format.height}, width={format.width}",
        )


class FormatRepository(ValueCatalog, Protocol):
    """Value catalog. Loads format values; matching is by name, height, and width."""

    def take_all(self) -> tuple[Format, ...]:
        """Returns every stored format row."""
        ...

    def row_id_matching(self, format: Format) -> int | None:
        """Returns the table id for a row with this triple, if one exists."""
        ...

    def add(self, format: Format) -> int:
        """Inserts this format value; the store assigns the lookup id.

        :param format: the format value.
        """
        ...

    def delete(self, format: Format) -> None:
        """Removes the row whose name, height, and width equal this value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        """
        ...