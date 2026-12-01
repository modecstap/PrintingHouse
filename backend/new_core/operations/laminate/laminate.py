"""One lamination of a press target."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.materials.film import FilmID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID


__all__ = ["Laminate"]


@dataclass(frozen=True, slots=True)
class Laminate:
    """Value Object. One lamination of a press target: the laminator
    and the operator.
    """

    laminator_id: LaminatorID
    operator_id: LaminatorOperatorID
    film: FilmID

    def __hash__(self) -> int:
        return hash((self.laminator_id, self.operator_id, self.film))
