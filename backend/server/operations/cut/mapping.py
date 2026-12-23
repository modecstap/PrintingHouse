"""Maps cut operation DTOs to domain and back."""

from __future__ import annotations

from backend.new_core.equipment.cutter import CutterID
from backend.new_core.operations.cut import Cut
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.server.operations.cut.dto import CutOpDto

__all__ = ["cut_from_dto", "cut_to_dto"]


def cut_from_dto(dto: CutOpDto) -> Cut:
    """Builds domain cut from JSON.

    :param dto: the dto.

    :return: the Cut result.
    """
    return Cut(
        cutter_id=CutterID(dto.cutter_id),
        operator_id=CutterOperatorID(dto.operator_id),
    )


def cut_to_dto(cut: Cut) -> CutOpDto:
    """Serializes domain cut to JSON.

    :param cut: the cut operation.

    :return: the CutOpDto result.
    """
    return CutOpDto(
        cutter_id=cut.cutter_id.value,
        operator_id=cut.operator_id.value,
    )