"""Chroma catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.value import ValueRepository
from backend.new_core.chroma.chroma import Chroma


__all__ = [
    "ChromaAlreadyExists",
    "ChromaNotFound",
    "ChromaInUse",
    "ChromaRepository",
]


class ChromaAlreadyExists(CatalogIdOccupied):
    """Reports that this name and CMYK fill tuple is already stored."""

    def __init__(self, chroma: Chroma) -> None:
        """Builds the repository error text.

        :param chroma: the occupied chroma value.
        """
        super().__init__(
            f"new: хрома уже есть, name={chroma.name}, "
            f"C={chroma.cyan.value}, M={chroma.magenta.value}, "
            f"Y={chroma.yellow.value}, K={chroma.black.value}",
        )


class ChromaNotFound(CatalogNotFound):
    """Reports that there is no catalog row matching this chroma value."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        chroma: Chroma,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param chroma: the missing chroma value.
        """
        super().__init__(
            f"{operation}: хромы нет, name={chroma.name}, "
            f"C={chroma.cyan.value}, M={chroma.magenta.value}, "
            f"Y={chroma.yellow.value}, K={chroma.black.value}",
        )




class ChromaInUse(StillReferenced):
    """Reports that another row still references this chroma."""

    def __init__(self, chroma: Chroma) -> None:
        """Builds the repository error text.

        :param chroma: the value still referenced elsewhere.
        """
        super().__init__(f"delete: хрома используется, name={chroma.name}, C={chroma.cyan.value}, M={chroma.magenta.value}, Y={chroma.yellow.value}, K={chroma.black.value}")


class ChromaRepository(ValueRepository[Chroma], Protocol):
    """Value catalog. Loads chroma values; matching is by name and CMYK fills."""

    def new(self, chroma: Chroma) -> None:
        """Stores this chroma value or rejects a duplicate.

        :param chroma: the chroma value.

        :raises ChromaAlreadyExists: if this tuple is already stored.
        """

    def delete(self, chroma: Chroma) -> None:
        """Removes the row matching this chroma value.

        :param chroma:

        :raises ChromaNotFound: if there is no matching row.
        :raises ChromaInUse: if another row still references this chroma.
        """
