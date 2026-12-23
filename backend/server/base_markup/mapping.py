"""Maps base markups to JSON DTOs."""

from __future__ import annotations

from backend.new_core.base_markup import BaseMarkups
from backend.new_core.values import Percent
from backend.server.base_markup.dto import BaseMarkupsDto

__all__ = ["base_markups_from_dto", "base_markups_to_dto"]


def base_markups_from_dto(dto: BaseMarkupsDto) -> BaseMarkups:
    """Builds domain base markups from JSON.

    :param dto: the dto.

    :return: the BaseMarkups result.
    """
    return BaseMarkups(
        parts=Percent(dto.parts_markup),
        binding=Percent(dto.binding_markup),
        additional_work=Percent(dto.additional_work_markup),
    )


def base_markups_to_dto(markups: BaseMarkups) -> BaseMarkupsDto:
    """Serializes company-wide default markups.

    :param markups: the markups.

    :return: the BaseMarkupsDto result.
    """
    return BaseMarkupsDto(
        parts_markup=markups.parts.value,
        binding_markup=markups.binding.value,
        additional_work_markup=markups.additional_work.value,
    )