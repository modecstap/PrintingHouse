"""GlueOperator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.personal.glue_operator.glue_operator import GlueOperator, GlueOperatorID


__all__ = [
    "GlueOperatorIdOccupied",
    "GlueOperatorNotFound",
    "GlueOperatorInUse",
    "GlueOperatorRepository",
]

GlueOperatorStoreOperation = Literal["save"]


class GlueOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a оператор клея id is already stored."""

    def __init__(
        self,
        operation: GlueOperatorStoreOperation,
        entity_id: GlueOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: оператор клея уже есть, id={entity_id.value}",
        )


class GlueOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: GlueOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: оператора клея нет, id={entity_id.value}")




class GlueOperatorInUse(StillReferenced):
    """Reports that another row still references this glue operator."""

    def __init__(self, entity_id: GlueOperatorID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор клея используется, id={entity_id.value}")


class GlueOperatorRepository(EntityRepository[GlueOperator, GlueOperatorID], Protocol):
    """Entity repository. Loads and stores glue_operators by identity."""

    def take(self, entity_id: GlueOperatorID) -> GlueOperator:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises GlueOperatorNotFound: if there is no row.
        :raises GlueOperatorInUse: if another row still references this glue operator.
"""
        ...

    def take_all(self) -> tuple[GlueOperator, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> GlueOperatorID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: GlueOperator) -> None:
        """Stores the row under its id.

        :param entity:

        :raises GlueOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: GlueOperator) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises GlueOperatorNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: GlueOperatorID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises GlueOperatorNotFound: if there is no row.
        :raises GlueOperatorInUse: if another row still references this catalog row.
        """
        ...
