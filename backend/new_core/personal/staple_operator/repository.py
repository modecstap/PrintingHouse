"""StapleOperator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.personal.staple_operator.staple_operator import StapleOperator, StapleOperatorID


__all__ = [
    "StapleOperatorIdOccupied",
    "StapleOperatorNotFound",
    "StapleOperatorInUse",
    "StapleOperatorRepository",
]

StapleOperatorStoreOperation = Literal["save"]


class StapleOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a оператор скобы id is already stored."""

    def __init__(
        self,
        operation: StapleOperatorStoreOperation,
        entity_id: StapleOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: оператор скобы уже есть, id={entity_id.value}",
        )


class StapleOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: StapleOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: оператора скобы нет, id={entity_id.value}")




class StapleOperatorInUse(StillReferenced):
    """Reports that another row still references this staple operator."""

    def __init__(self, entity_id: StapleOperatorID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор скобы используется, id={entity_id.value}")


class StapleOperatorRepository(EntityRepository[StapleOperator, StapleOperatorID], Protocol):
    """Entity repository. Loads and stores staple_operators by identity."""

    def take(self, entity_id: StapleOperatorID) -> StapleOperator:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises StapleOperatorNotFound: if there is no row.
        :raises StapleOperatorInUse: if another row still references this staple operator.
"""
        ...

    def take_all(self) -> tuple[StapleOperator, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> StapleOperatorID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: StapleOperator) -> None:
        """Stores the row under its id.

        :param entity:

        :raises StapleOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: StapleOperator) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises StapleOperatorNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: StapleOperatorID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises StapleOperatorNotFound: if there is no row.
        :raises StapleOperatorInUse: if another row still references this catalog row.
        """
        ...
