"""Per-page equipment and materials used to assemble a print run."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.materials.sheet import SheetID
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print


__all__ = ["PageOperations"]


@dataclass(frozen=True, slots=True)
class PageOperations:
    """Optional run steps plus the press sheet for imposition."""

    press_sheet: SheetID
    print: Print | None = None  # pylint: disable=redefined-builtin
    laminate: Laminate | None = None
    die_cut: DieCut | None = None
    cut: Cut | None = None