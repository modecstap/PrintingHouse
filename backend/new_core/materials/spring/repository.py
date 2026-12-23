"""Spring catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.materials.spring.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    StripSpring,
)


__all__ = [
    "SpringIdOccupied",
    "SpringNotFound",
    "SpringInUse",
    "SpringRepository",
]

SpringStoreOperation = Literal["save"]


class SpringIdOccupied(CatalogIdOccupied):
    """Reports that a spring id is already stored."""

    def __init__(
        self,
        operation: SpringStoreOperation,
        spring_id: SpringID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param spring_id: id of the spring.
        """
        super().__init__(
            f"{operation}: пружина уже есть, id={spring_id.value}",
        )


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




class SpringInUse(StillReferenced):
    """Reports that another row still references this spring."""

    def __init__(self, spring_id: SpringID) -> None:
        """Builds the repository error text.

        :param spring_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: пружина используется, id={spring_id.value}")


class SpringRepository(EntityRepository[Spring, SpringID], Protocol):
    """Entity repository. Loads springs by identity."""

    def take(self, spring_id: SpringID) -> Spring:
        """Returns the spring with this id.

        :param spring_id: id of the spring.

        :raises SpringNotFound: if there is no spring.
        :raises SpringInUse: if another row still references this spring.
        """
        ...

    def take_all(self) -> tuple[Spring, ...]:
        """Returns every stored spring."""
        ...

    def next_id(self) -> SpringID:
        """Returns the next spring id from the store sequence."""
        ...

    def save(self, spring: BobbinSpring | StripSpring) -> None:
        """Stores the spring under its id.

        :param spring:

        :raises SpringIdOccupied: if that id is already stored.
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
        :raises SpringInUse: if another row still references this catalog row.
        """
        ...