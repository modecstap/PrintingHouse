"""Maps staple operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["staple_operator_from_dto", "staple_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def staple_operator_from_dto(dto: OperatorDto) -> StapleOperator:
    """Parses staple operator DTO."""
    return StapleOperator(
        id=StapleOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def staple_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> StapleOperator:
    """Builds staple operator for replace."""
    parsed = staple_operator_from_dto(dto)
    return replace(parsed, id=StapleOperatorID(operator_id))