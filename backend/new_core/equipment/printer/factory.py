"""Builds printer catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.printer.printer import Printer, PrinterPrices
from backend.new_core.equipment.printer.repository import PrinterRepository


__all__ = ["PrinterFactory"]


class PrinterFactory:
    """Allocates printer ids and builds printers."""

    def __init__(self, printers: PrinterRepository) -> None:
        """Initializes this instance.

        :param printers: the printers.
        """
        self._printers = printers

    def create(
        self,
        name: str,
        prices: PrinterPrices,
    ) -> Printer:
        """Builds a printer with a generated id.

        :param name: the name.
        :param prices: the prices.

        :return: the Printer result.
        """
        return Printer(
            id=self._printers.next_id(),
            name=name,
            prices=prices,
        )