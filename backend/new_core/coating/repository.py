"""Coating catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.coating.coating import Coating
from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.value import ValueRepository


__all__ = [
    "CoatingAlreadyExists",
    "CoatingInUse",
    "CoatingNotFound",
    "CoatingRepository",
]


class CoatingAlreadyExists(CatalogIdOccupied):
    """Reports that this coating name is already stored."""

    def __init__(self, coating: Coating) -> None:
        """Builds the repository error text.

        :param coating: the occupied coating value.
        """
        super().__init__(f"new: покрытие уже есть, name={coating.name}")


class CoatingNotFound(CatalogNotFound):
    """Reports that there is no catalog row matching this coating value."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        coating: Coating,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param coating: the missing coating value.
        """
        super().__init__(f"{operation}: покрытия нет, name={coating.name}")


class CoatingInUse(StillReferenced):
    """Reports that a film still references this coating row."""

    def __init__(self, coating: Coating) -> None:
        """Builds the repository error text.

        :param coating: the coating value still referenced by a film.
        """
        super().__init__(f"delete: покрытие используется, name={coating.name}")


class CoatingRepository(ValueRepository[Coating], Protocol):
    """Value catalog. Loads coating values; matching is by name."""

    def new(self, coating: Coating) -> None:
        """Stores this coating or rejects a duplicate name.

        :param coating: the coating value.

        :raises CoatingAlreadyExists: if this name is already stored.
        """

    def delete(self, coating: Coating) -> None:
        """Removes the row matching this coating value.

        :param coating:

        :raises CoatingNotFound: if there is no matching row.
        :raises CoatingInUse: if a film still references this coating.
        """