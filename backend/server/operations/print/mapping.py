"""Maps print operation DTOs to domain and back."""

from __future__ import annotations

from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.sheet import Sheet
from backend.new_core.operations.print import Print
from backend.new_core.personal.press_operator import PressOperatorID
from backend.server.operations.print.dto import PrintOpDto

__all__ = ["print_from_dto", "print_to_dto"]


def print_from_dto(dto: PrintOpDto, sheet: Sheet) -> Print:
    """Builds domain print from JSON and the press sheet.

    :param dto: the dto.
    :param sheet: press sheet for this page.

    :return: the Print result.
    """
    return Print(
        printer_id=PrinterID(dto.printer_id),
        operator_id=PressOperatorID(dto.operator_id),
        sheet=sheet,
    )


def print_to_dto(printing: Print) -> PrintOpDto:
    """Serializes domain print to JSON.

    :param printing: the print operation.

    :return: the PrintOpDto result.
    """
    return PrintOpDto(
        printer_id=printing.printer_id.value,
        operator_id=printing.operator_id.value,
    )