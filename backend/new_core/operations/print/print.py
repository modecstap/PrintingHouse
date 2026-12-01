"""One print of a press target."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.sheet import Sheet
from backend.new_core.personal.press_operator import PressOperatorID


__all__ = ["Print"]


@dataclass(frozen=True, slots=True)
class Print:
    """Value Object. One print of a press target: the printer and the operator.
    """

    printer_id: PrinterID
    operator_id: PressOperatorID
    sheet: Sheet

    def __hash__(self) -> int:
        return hash((self.printer_id, self.operator_id, self.sheet.id))
