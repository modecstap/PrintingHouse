"""Spring catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import CatalogNotFound, CatalogStoreOperation
from backend.new_core.catalog.store import EntityRepository
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.values.money import Money


__all__ = ["SpringNotFound", "SpringRepository"]


class SpringNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        spring_id: SpringID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param spring_id: id of the row.
        """
        super().__init__(f"{operation}: пружины нет, id={spring_id.value}")


class SpringRepository(EntityRepository[Spring, SpringID], Protocol):
    """Entity repository. Loads springs by identity. The store assigns that id on add."""

    def take(self, spring_id: SpringID) -> Spring:
        """Returns the spring with this id.

        :param spring_id: id of the spring.

        :raises SpringNotFound: if there is no spring.
        """
        ...

    def take_all(self) -> tuple[Spring, ...]:
        """Returns every stored spring."""
        ...

    def add(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
    ) -> SpringID:
        """Inserts this spring; the store assigns the id.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.

        :raises InvalidInput: when fields disagree with ``kind``.
        """
        ...

    def replace(self, spring: BobbinSpring | StripSpring) -> None:
        """Overwrites non-id fields of an existing spring.

        :param spring: full spring value including id.

        :raises SpringNotFound: if there is no spring with this id.
        """
        ...

    def delete(self, spring_id: SpringID) -> None:
        """Removes the spring with this id.

        :param spring_id:

        :raises SpringNotFound: if there is no spring.
        """
        ...