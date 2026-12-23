"""Maps die-cut operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["die_cut_operator_from_dto", "die_cut_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def die_cut_operator_from_dto(dto: OperatorDto) -> DieCutterOperator:
    """Handles die cut operator from dto.

    :param dto: the dto.

    :return: the DieCutterOperator result.
    """
    return DieCutterOperator(
        id=DieCutterOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def die_cut_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> DieCutterOperator:
    """Handles die cut operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the DieCutterOperator result.
    """
    parsed = die_cut_operator_from_dto(dto)
    return replace(parsed, id=DieCutterOperatorID(operator_id))