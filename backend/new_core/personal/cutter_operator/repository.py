"""Cutter operator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, CatalogStoreOperation, StillReferenced
from backend.new_core.store import EntityRepository
from backend.new_core.personal.cutter_operator.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)

__all__ = [
    "CutterOperatorIdOccupied",
    "CutterOperatorNotFound",
    "CutterOperatorInUse",
    "CutterOperatorRepository",
]

CutterOperatorStoreOperation = Literal["save"]


class CutterOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a cutter operator id is already stored."""

    def __init__(
        self,
        operation: CutterOperatorStoreOperation,
        operator_id: CutterOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the operator.
        """
        super().__init__(
            f"{operation}: оператор резки уже есть, id={operator_id.value}",
        )




class CutterOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        operator_id: CutterOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param operator_id: id of the row.
        """
        super().__init__(f"{operation}: оператора резки нет, id={operator_id.value}")



class CutterOperatorInUse(StillReferenced):
    """Reports that another row still references this cutter operator."""

    def __init__(self, operator_id: CutterOperatorID) -> None:
        """Builds the repository error text.

        :param operator_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор резки используется, id={operator_id.value}")


class CutterOperatorRepository(
    EntityRepository[CutterOperator, CutterOperatorID],
    Protocol,
):
    """Entity repository. Loads and stores cutter operators by identity."""

    def take(self, operator_id: CutterOperatorID) -> CutterOperator:
        """Returns the cutter operator with this id.

        :param operator_id: id of the operator.

        :raises CutterOperatorNotFound: if there is no operator.
        :raises CutterOperatorInUse: if another row still references this cutter operator.
"""
        ...

    def take_all(self) -> tuple[CutterOperator, ...]:
        """Returns every stored cutter operator.
"""
        ...

    def next_id(self) -> CutterOperatorID:
        """Returns the next cutter operator id from the store sequence.
"""
        ...

    def save(self, operator: CutterOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises CutterOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, operator: CutterOperator) -> None:
        """Overwrites non-id fields of an existing cutter operator.

        :param operator:

        :raises CutterOperatorNotFound: if there is no operator with this id.
        """
        ...

    def delete(self, operator_id: CutterOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises CutterOperatorNotFound: if there is no operator.
        :raises CutterOperatorInUse: if another row still references this catalog row.
        """
        ...
