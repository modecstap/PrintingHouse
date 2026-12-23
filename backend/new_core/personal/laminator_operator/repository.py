"""Laminator operator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, CatalogStoreOperation, StillReferenced
from backend.new_core.store import EntityRepository
from backend.new_core.personal.laminator_operator.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)

__all__ = [
    "LaminatorOperatorIdOccupied",
    "LaminatorOperatorNotFound",
    "LaminatorOperatorInUse",
    "LaminatorOperatorRepository",
]

LaminatorOperatorStoreOperation = Literal["save"]


class LaminatorOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a laminator operator id is already stored."""

    def __init__(
        self,
        operation: LaminatorOperatorStoreOperation,
        operator_id: LaminatorOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the operator.
        """
        super().__init__(
            f"{operation}: оператор ламинации уже есть, id={operator_id.value}",
        )




class LaminatorOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        operator_id: LaminatorOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the row.
        """
        super().__init__(f"{operation}: оператора ламинации нет, id={operator_id.value}")



class LaminatorOperatorInUse(StillReferenced):
    """Reports that another row still references this laminator operator."""

    def __init__(self, operator_id: LaminatorOperatorID) -> None:
        """Builds the repository error text.

        :param operator_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор ламинации используется, id={operator_id.value}")


class LaminatorOperatorRepository(
    EntityRepository[LaminatorOperator, LaminatorOperatorID],
    Protocol,
):
    """Entity repository. Loads and stores laminator operators by identity."""

    def take(self, operator_id: LaminatorOperatorID) -> LaminatorOperator:
        """Returns the laminator operator with this id.

        :param operator_id: id of the operator.

        :raises LaminatorOperatorNotFound: if there is no operator.
        :raises LaminatorOperatorInUse: if another row still references this laminator operator.
"""
        ...

    def take_all(self) -> tuple[LaminatorOperator, ...]:
        """Returns every stored laminator operator.
"""
        ...

    def next_id(self) -> LaminatorOperatorID:
        """Returns the next laminator operator id from the store sequence.
"""
        ...

    def save(self, operator: LaminatorOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises LaminatorOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, operator: LaminatorOperator) -> None:
        """Overwrites non-id fields of an existing laminator operator.

        :param operator:

        :raises LaminatorOperatorNotFound: if there is no operator with this id.
        """
        ...

    def delete(self, operator_id: LaminatorOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises LaminatorOperatorNotFound: if there is no operator.
        :raises LaminatorOperatorInUse: if another row still references this catalog row.
        """
        ...
