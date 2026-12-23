"""Format catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.value import ValueRepository
from backend.new_core.format.format import Format


__all__ = ["FormatInUse", "FormatNotFound", "FormatRepository", "FormatTripleExists"]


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




class FormatInUse(StillReferenced):
    """Reports that another row still references this format."""

    def __init__(self, format: Format) -> None:
        """Builds the repository error text.

        :param format: the value still referenced elsewhere.
        """
        super().__init__(f"delete: формат используется, name={format.name}, height={format.height}, width={format.width}")


class FormatRepository(ValueRepository[Format], Protocol):
    """Value catalog. Loads format values; matching is by name, height, and width."""

    def new(self, format: Format) -> None:
        """Stores this format or rejects a duplicate triple.

        :param format: the format value.

        :raises FormatTripleExists: if this triple is already stored.
        """

    def delete(self, format: Format) -> None:
        """Removes the row whose name, height, and width equal this value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        :raises FormatInUse: if another row still references this format.
        """
