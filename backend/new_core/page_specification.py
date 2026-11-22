"""Finished-product fields of one product page."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.operations.laminate.lamination import Lamination


__all__ = ["PageSpecification"]


@dataclass(frozen=True, slots=True)
class PageSpecification:
    """Value Object. Finished product of one page: format, paper, chroma,
    lamination, film, die cut, and edges.
    """

    target: Format
    paper_type: PaperType
    paper_density: PaperDensity
    chroma: Chroma
    lamination: Lamination
    film_id: FilmID | None
    die_cut: bool
    edges: Edges

    def __post_init__(self) -> None:
        """Rejects a film that does not match the lamination multiplicity.

        :raises InvalidInput: if film is set when lamination is DONT, or
            missing when lamination is ONE_ZERO or ONE_ONE.
        """
        needs_film = self.lamination in (
            Lamination.ONE_ZERO,
            Lamination.ONE_ONE,
        )
        if self.lamination is Lamination.DONT and self.film_id is not None:
            raise InvalidInput(
                subject="PageSpecification",
                reason="при ламинации «Нет» плёнка не задаётся",
            )
        if needs_film and self.film_id is None:
            raise InvalidInput(
                subject="PageSpecification",
                reason="нет плёнки",
            )
