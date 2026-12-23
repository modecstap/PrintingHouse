"""Maps laminate operation DTOs to domain and back."""

from __future__ import annotations

from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.materials.film import FilmID
from backend.new_core.operations.laminate import Laminate
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.server.operations.laminate.dto import LaminateOpDto

__all__ = ["laminate_from_dto", "laminate_to_dto"]


def laminate_from_dto(dto: LaminateOpDto, film_id: FilmID | None) -> Laminate:
    """Builds domain laminate from JSON and the page film id.

    :param dto: the dto.
    :param film_id: film from the page specification.

    :return: the Laminate result.
    """
    return Laminate(
        laminator_id=LaminatorID(dto.laminator_id),
        operator_id=LaminatorOperatorID(dto.operator_id),
        # PrintRunFactory.validate_page_operations rejects DONT + laminate first.
        film=film_id,  # type: ignore[arg-type]
    )


def laminate_to_dto(laminate: Laminate) -> LaminateOpDto:
    """Serializes domain laminate to JSON.

    :param laminate: the laminate operation.

    :return: the LaminateOpDto result.
    """
    return LaminateOpDto(
        laminator_id=laminate.laminator_id.value,
        operator_id=laminate.operator_id.value,
    )