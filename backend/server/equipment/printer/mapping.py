"""Maps printer catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.equipment.printer.dto import PrinterDto, PrinterWriteDto

__all__ = [
    "printer_to_dto",
    "printer_from_dto",
    "printer_from_write_dto",
    "printer_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def printer_to_dto(printer: Printer) -> PrinterDto:
    """Handles printer to dto.

    :param printer: the printer.

    :return: the PrinterDto result.
    """
    return PrinterDto(
        id=printer.id.value,
        name=printer.name,
        startup=str(printer.prices.startup.amount),
        cyan=str(printer.prices.cyan.amount),
        magenta=str(printer.prices.magenta.amount),
        yellow=str(printer.prices.yellow.amount),
        black=str(printer.prices.black.amount),
    )


def printer_from_dto(dto: PrinterDto) -> Printer:
    """Handles printer from dto.

    :param dto: the dto.

    :return: the Printer result.
    """
    return Printer(
        id=PrinterID(dto.id),
        name=dto.name,
        prices=PrinterPrices(
            startup=_money(dto.startup),
            cyan=_money(dto.cyan),
            magenta=_money(dto.magenta),
            yellow=_money(dto.yellow),
            black=_money(dto.black),
        ),
    )


def printer_from_write_dto(
    dto: PrinterWriteDto,
) -> tuple[str, PrinterPrices]:
    """Handles printer from write dto.

    :param dto: the dto.

    :return: the tuple[str, PrinterPrices] result.
    """
    return (
        dto.name,
        PrinterPrices(
            startup=_money(dto.startup),
            cyan=_money(dto.cyan),
            magenta=_money(dto.magenta),
            yellow=_money(dto.yellow),
            black=_money(dto.black),
        ),
    )


def printer_replace_from_dto(printer_id: int, dto: PrinterDto) -> Printer:
    """Handles printer replace from dto.

    :param printer_id: id of the printer.
    :param dto: the dto.

    :return: the Printer result.
    """
    parsed = printer_from_dto(dto)
    return replace(parsed, id=PrinterID(printer_id))