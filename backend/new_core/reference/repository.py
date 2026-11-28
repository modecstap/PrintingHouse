"""Reference catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
)
from backend.new_core.catalog.value import ValueRepository
from backend.new_core.reference.reference import Reference


__all__ = [
    "ReferenceAlreadyExists",
    "ReferenceNotFound",
    "ReferenceRepository",
]


class ReferenceAlreadyExists(CatalogIdOccupied):
    """Reports that this name, description, and order id are already stored."""

    def __init__(self, reference: Reference) -> None:
        """Builds the repository error text.

        :param reference: the occupied reference value.
        """
        super().__init__(
            f"new: эталон уже есть, name={reference.name}, "
            f"description={reference.description}, "
            f"order_id={reference.order_id.value}",
        )


class ReferenceNotFound(CatalogNotFound):
    """Reports that there is no catalog row matching this reference value."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        reference: Reference,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param reference: the missing reference value.
        """
        super().__init__(
            f"{operation}: эталона нет, name={reference.name}, "
            f"description={reference.description}, "
            f"order_id={reference.order_id.value}",
        )


class ReferenceRepository(ValueRepository[Reference], Protocol):
    """Value catalog. Loads reference values; matching is by name, description, and order id."""

    def new(self, reference: Reference) -> None:
        """Stores this reference or rejects a duplicate.

        :param reference: the reference value.

        :raises ReferenceAlreadyExists: if this tuple is already stored.
        """

    def delete(self, reference: Reference) -> None:
        """Removes the row matching this reference value.

        :param reference:

        :raises ReferenceNotFound: if there is no matching row.
        """