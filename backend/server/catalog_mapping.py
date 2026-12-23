"""Maps equipment and staff catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.values import Money
from backend.server.chroma.mapping import chroma_from_dto, chroma_to_dto
from backend.server.coating.mapping import coating_from_dto, coating_to_dto
from backend.server.edges.mapping import edges_from_dto, edges_to_dto
from backend.server.format.mapping import format_from_dto, format_to_dto
from backend.server.materials.film.mapping import (
    film_from_write_dto,
    film_replace_from_dto,
    film_to_read_dto,
)
from backend.server.materials.glue.mapping import (
    glue_from_write_dto,
    glue_replace_from_dto,
    glue_to_read_dto,
)
from backend.server.materials.sheet.mapping import (
    sheet_from_read_dto,
    sheet_from_write_dto,
    sheet_replace_from_dto,
    sheet_to_read_dto,
)
from backend.server.materials.spring.mapping import (
    spring_from_write_dto,
    spring_replace_from_dto,
    spring_to_read_dto,
)
from backend.server.materials.staple.mapping import (
    staple_from_write_dto,
    staple_replace_from_dto,
    staple_to_read_dto,
)
from backend.server.equipment.cutter.mapping import (
    cutter_from_dto,
    cutter_from_write_dto,
    cutter_replace_from_dto,
    cutter_to_dto,
)
from backend.server.equipment.glue_binder.mapping import (
    glue_binder_from_dto,
    glue_binder_from_write_dto,
    glue_binder_replace_from_dto,
    glue_binder_to_dto,
)
from backend.server.equipment.laminator.mapping import (
    laminator_from_dto,
    laminator_from_write_dto,
    laminator_replace_from_dto,
    laminator_to_dto,
)
from backend.server.equipment.printer.mapping import (
    printer_from_dto,
    printer_from_write_dto,
    printer_replace_from_dto,
    printer_to_dto,
)
from backend.server.equipment.spiral_binder.mapping import (
    spiral_binder_from_dto,
    spiral_binder_from_write_dto,
    spiral_binder_replace_from_dto,
    spiral_binder_to_dto,
)
from backend.server.equipment.staple_binder.mapping import (
    staple_binder_from_dto,
    staple_binder_from_write_dto,
    staple_binder_replace_from_dto,
    staple_binder_to_dto,
)
from dataclasses import replace

from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.server.schemas import (
    OperatorDto,
    OperatorWriteDto,
)

from backend.server.decimal_input import decimal_from_amount_str


__all__ = [
    "printer_to_dto",
    "printer_from_dto",
    "printer_from_write_dto",
    "laminator_to_dto",
    "laminator_from_dto",
    "laminator_from_write_dto",
    "cutter_to_dto",
    "cutter_from_dto",
    "cutter_from_write_dto",
    "operator_to_dto",
    "press_operator_from_dto",
    "operator_from_write_dto",
    "laminator_operator_from_dto",
    "cutter_operator_from_dto",
    "die_cut_operator_from_dto",
    "printer_replace_from_dto",
    "laminator_replace_from_dto",
    "cutter_replace_from_dto",
    "press_operator_replace_from_dto",
    "laminator_operator_replace_from_dto",
    "cutter_operator_replace_from_dto",
    "die_cut_operator_replace_from_dto",
    "film_to_read_dto",
    "film_from_write_dto",
    "film_replace_from_dto",
    "spring_to_read_dto",
    "spring_from_write_dto",
    "spring_replace_from_dto",
    "sheet_to_read_dto",
    "sheet_from_write_dto",
    "sheet_replace_from_dto",
    "sheet_from_read_dto",
    "edges_from_dto",
    "edges_to_dto",
    "chroma_from_dto",
    "chroma_to_dto",
    "coating_from_dto",
    "coating_to_dto",
    "format_from_dto",
    "format_to_dto",
    "staple_to_read_dto",
    "staple_from_write_dto",
    "staple_replace_from_dto",
    "glue_to_read_dto",
    "glue_from_write_dto",
    "glue_replace_from_dto",
    "staple_binder_to_dto",
    "staple_binder_from_dto",
    "staple_binder_from_write_dto",
    "staple_binder_replace_from_dto",
    "glue_binder_to_dto",
    "glue_binder_from_dto",
    "glue_binder_from_write_dto",
    "glue_binder_replace_from_dto",
    "spiral_binder_to_dto",
    "spiral_binder_from_dto",
    "spiral_binder_from_write_dto",
    "spiral_binder_replace_from_dto",
    "staple_operator_from_dto",
    "staple_operator_replace_from_dto",
    "glue_operator_from_dto",
    "glue_operator_replace_from_dto",
    "spiral_operator_from_dto",
    "spiral_operator_replace_from_dto",
]

def _money(amount: str) -> Money:
    """Handles money.

    :param amount: the amount.

    :return: the Money result.
    """
    return Money(decimal_from_amount_str(amount))


def operator_to_dto(operator: PressOperator | LaminatorOperator |
                    CutterOperator | DieCutterOperator) -> OperatorDto:
    """Handles operator to dto.

    :param operator: the operator.

    :return: the OperatorDto result.
    """
    return OperatorDto(
        id=operator.id.value,
        name=operator.name,
        salary_by_operation=str(operator.salary_by_operation.amount),
    )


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


def operator_from_write_dto(dto: OperatorWriteDto) -> tuple[str, Money]:
    """Handles operator from write dto.

    :param dto: the dto.

    :return: the tuple[str, Money] result.
    """
    return dto.name, _money(dto.salary_by_operation)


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


def press_operator_replace_from_dto(
        operator_id: int,
        dto: OperatorDto) -> PressOperator:
    """Handles press operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the PressOperator result.
    """
    parsed = press_operator_from_dto(dto)
    return replace(parsed, id=PressOperatorID(operator_id))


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


def cutter_operator_replace_from_dto(
        operator_id: int,
        dto: OperatorDto) -> CutterOperator:
    """Handles cutter operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the CutterOperator result.
    """
    parsed = cutter_operator_from_dto(dto)
    return replace(parsed, id=CutterOperatorID(operator_id))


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

