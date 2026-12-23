"""Maps staff operators to shared JSON DTOs."""

from __future__ import annotations

from backend.new_core.personal.cutter_operator import CutterOperator
from backend.new_core.personal.die_cutter_operator import DieCutterOperator
from backend.new_core.personal.glue_operator import GlueOperator
from backend.new_core.personal.laminator_operator import LaminatorOperator
from backend.new_core.personal.press_operator import PressOperator
from backend.new_core.personal.spiral_operator import SpiralOperator
from backend.new_core.personal.staple_operator import StapleOperator
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.personal.dto import OperatorDto, OperatorWriteDto

__all__ = ["operator_to_dto", "operator_from_write_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def operator_to_dto(
    operator: PressOperator
    | LaminatorOperator
    | CutterOperator
    | DieCutterOperator
    | StapleOperator
    | GlueOperator
    | SpiralOperator,
) -> OperatorDto:
    """Handles operator to dto.

    :param operator: the operator.

    :return: the OperatorDto result.
    """
    return OperatorDto(
        id=operator.id.value,
        name=operator.name,
        salary_by_operation=str(operator.salary_by_operation.amount),
    )


def operator_from_write_dto(dto: OperatorWriteDto) -> tuple[str, Money]:
    """Handles operator from write dto.

    :param dto: the dto.

    :return: the tuple[str, Money] result.
    """
    return dto.name, _money(dto.salary_by_operation)