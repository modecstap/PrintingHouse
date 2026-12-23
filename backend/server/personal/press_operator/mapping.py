"""Maps press operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.press_operator import PressOperator, PressOperatorID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["press_operator_from_dto", "press_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def press_operator_from_dto(dto: OperatorDto) -> PressOperator:
    """Handles press operator from dto.

    :param dto: the dto.

    :return: the PressOperator result.
    """
    return PressOperator(
        id=PressOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def press_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> PressOperator:
    """Handles press operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the PressOperator result.
    """
    parsed = press_operator_from_dto(dto)
    return replace(parsed, id=PressOperatorID(operator_id))