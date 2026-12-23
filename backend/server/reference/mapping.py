"""Maps reference domain objects to HTTP DTOs."""

from __future__ import annotations

from backend.new_core.order import OrderID
from backend.new_core.reference import Reference
from backend.server.reference.dto import ReferenceDto

__all__ = [
    "reference_from_dto",
    "reference_to_dto",
]


def reference_from_dto(dto: ReferenceDto) -> Reference:
    """Builds a domain reference from JSON.

    :param dto: the dto.

    :return: the Reference result.
    """
    return Reference(
        name=dto.name,
        description=dto.description,
        order_id=OrderID(dto.order_id),
    )


def reference_to_dto(reference: Reference) -> ReferenceDto:
    """Serializes a reference row.

    :param reference: the reference.

    :return: the ReferenceDto result.
    """
    return ReferenceDto(
        name=reference.name,
        description=reference.description,
        order_id=reference.order_id.value,
    )