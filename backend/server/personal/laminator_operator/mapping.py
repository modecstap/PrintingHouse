"""Maps laminator operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["laminator_operator_from_dto", "laminator_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def laminator_operator_from_dto(dto: OperatorDto) -> LaminatorOperator:
    """Handles laminator operator from dto.

    :param dto: the dto.

    :return: the LaminatorOperator result.
    """
    return LaminatorOperator(
        id=LaminatorOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def laminator_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> LaminatorOperator:
    """Handles laminator operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the LaminatorOperator result.
    """
    parsed = laminator_operator_from_dto(dto)
    return replace(parsed, id=LaminatorOperatorID(operator_id))