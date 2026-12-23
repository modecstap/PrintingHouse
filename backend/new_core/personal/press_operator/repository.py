"""Press operator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, CatalogStoreOperation, StillReferenced
from backend.new_core.store import EntityRepository
from backend.new_core.personal.press_operator.press_operator import (
    PressOperator,
    PressOperatorID,
)

__all__ = [
    "PressOperatorIdOccupied",
    "PressOperatorNotFound",
    "PressOperatorInUse",
    "PressOperatorRepository",
]

PressOperatorStoreOperation = Literal["save"]


class PressOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a press operator id is already stored."""

    def __init__(
        self,
        operation: PressOperatorStoreOperation,
        operator_id: PressOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the operator.
        """
        super().__init__(
            f"{operation}: оператор печати уже есть, id={operator_id.value}",
        )




class PressOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        operator_id: PressOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the row.
        """
        super().__init__(f"{operation}: оператора печати нет, id={operator_id.value}")



class PressOperatorInUse(StillReferenced):
    """Reports that another row still references this press operator."""

    def __init__(self, operator_id: PressOperatorID) -> None:
        """Builds the repository error text.

        :param operator_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор печати используется, id={operator_id.value}")


class PressOperatorRepository(
    EntityRepository[PressOperator, PressOperatorID],
    Protocol,
):
    """Entity repository. Loads and stores press operators by identity."""

    def take(self, operator_id: PressOperatorID) -> PressOperator:
        """Returns the press operator with this id.

        :param operator_id: id of the operator.

        :raises PressOperatorNotFound: if there is no operator.
        :raises PressOperatorInUse: if another row still references this press operator.
"""
        ...

    def take_all(self) -> tuple[PressOperator, ...]:
        """Returns every stored press operator.
"""
        ...

    def next_id(self) -> PressOperatorID:
        """Returns the next press operator id from the store sequence.
"""
        ...

    def save(self, operator: PressOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises PressOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, operator: PressOperator) -> None:
        """Overwrites non-id fields of an existing press operator.

        :param operator:

        :raises PressOperatorNotFound: if there is no operator with this id.
        """
        ...

    def delete(self, operator_id: PressOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises PressOperatorNotFound: if there is no operator.
        :raises PressOperatorInUse: if another row still references this catalog row.
        """
        ...
