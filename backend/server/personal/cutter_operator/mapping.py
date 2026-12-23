"""Maps cutter operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.cutter_operator import CutterOperator, CutterOperatorID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["cutter_operator_from_dto", "cutter_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def cutter_operator_from_dto(dto: OperatorDto) -> CutterOperator:
    """Handles cutter operator from dto.

    :param dto: the dto.

    :return: the CutterOperator result.
    """
    return CutterOperator(
        id=CutterOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def cutter_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> CutterOperator:
    """Handles cutter operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the CutterOperator result.
    """
    parsed = cutter_operator_from_dto(dto)
    return replace(parsed, id=CutterOperatorID(operator_id))