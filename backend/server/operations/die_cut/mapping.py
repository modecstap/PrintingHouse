"""Maps die cut operation DTOs to domain and back."""

from __future__ import annotations

from backend.new_core.operations.die_cut import DieCut
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.server.operations.die_cut.dto import DieCutOpDto

__all__ = ["die_cut_from_dto", "die_cut_to_dto"]


def die_cut_from_dto(dto: DieCutOpDto) -> DieCut:
    """Builds domain die cut from JSON.

    :param dto: the dto.

    :return: the DieCut result.
    """
    return DieCut(operator_id=DieCutterOperatorID(dto.operator_id))


def die_cut_to_dto(die_cut: DieCut) -> DieCutOpDto:
    """Serializes domain die cut to JSON.

    :param die_cut: the die cut operation.

    :return: the DieCutOpDto result.
    """
    return DieCutOpDto(operator_id=die_cut.operator_id.value)