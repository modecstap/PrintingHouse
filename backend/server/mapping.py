"""Maps JSON DTOs to domain objects and back."""

from __future__ import annotations

from backend.server.base_markup.mapping import (
    base_markups_from_dto,
    base_markups_to_dto,
)
from backend.server.order.mapping import order_to_dto, report_to_dto
from backend.server.product.mapping import product_from_dto, product_to_dto
from backend.server.reference.mapping import reference_from_dto, reference_to_dto

__all__ = [
    "product_from_dto",
    "product_to_dto",
    "order_to_dto",
    "report_to_dto",
    "reference_from_dto",
    "reference_to_dto",
    "base_markups_from_dto",
    "base_markups_to_dto",
]