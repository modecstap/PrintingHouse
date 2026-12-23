"""Maps glue operator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto

__all__ = ["glue_operator_from_dto", "glue_operator_replace_from_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def glue_operator_from_dto(dto: OperatorDto) -> GlueOperator:
    """Parses glue operator DTO."""
    return GlueOperator(
        id=GlueOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def glue_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> GlueOperator:
    """Builds glue operator for replace."""
    parsed = glue_operator_from_dto(dto)
    return replace(parsed, id=GlueOperatorID(operator_id))