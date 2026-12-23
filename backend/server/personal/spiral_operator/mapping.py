"""Maps spiral operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["spiral_operator_from_dto", "spiral_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def spiral_operator_from_dto(dto: OperatorDto) -> SpiralOperator:
    """Parses spiral operator DTO."""
    return SpiralOperator(
        id=SpiralOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def spiral_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> SpiralOperator:
    """Builds spiral operator for replace."""
    parsed = spiral_operator_from_dto(dto)
    return replace(parsed, id=SpiralOperatorID(operator_id))