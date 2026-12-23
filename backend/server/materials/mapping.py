"""Maps paper values to JSON DTOs."""

from __future__ import annotations

from backend.new_core.materials import Paper, PaperDensity, PaperType
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.materials.dto import PaperDto

__all__ = ["paper_from_dto", "paper_to_dto"]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def paper_from_dto(dto: PaperDto) -> Paper:
    """Builds domain paper from a DTO."""
    return Paper(
        density=PaperDensity(dto.density),
        thickness=dto.thickness,
        type=PaperType(dto.name),
        price_per_kilo=_money(dto.price_per_kilo),
    )


def paper_to_dto(paper: Paper) -> PaperDto:
    """Maps domain paper to a DTO."""
    return PaperDto(
        density=paper.density.value,
        thickness=paper.thickness,
        name=paper.type.value,
        price_per_kilo=str(paper.price_per_kilo.amount),
    )