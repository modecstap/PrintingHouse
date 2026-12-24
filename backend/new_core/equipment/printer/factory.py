"""Builds printer catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.printer.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer.repository import PrinterRepository
from backend.new_core.name import stripped_required_name


__all__ = ["PrinterFactory"]


class PrinterFactory:
    """Allocates printer ids and builds printers."""

    def __init__(self, printers: PrinterRepository) -> None:
        """Initializes this instance.

        :param printers: the printers.
        """
        self._printers = printers

    def new(
        self,
        name: str,
        prices: PrinterPrices,
    ) -> Printer:
        """Builds a printer with a generated id and validated name.

        :param name: the name.
        :param prices: the prices.

        :raises InvalidInput: when the stripped name is empty.

        :return: the Printer result.
        """
        name = stripped_required_name(name, "printer")
        return Printer(
            id=self._printers.next_id(),
            name=name,
            prices=prices,
        )

    @classmethod
    def rehydrate(  # pylint: disable=redefined-builtin
        cls,
        id: PrinterID,
        name: str,
        prices: PrinterPrices,
    ) -> Printer:
        """Rebuilds a printer from persisted fields without allocating an id.

        :param id: stored printer id.
        :param name: stored name.
        :param prices: stored ink prices.

        :return: printer, marked corrupt when the stored name is blank.
        """
        printer = Printer(id=id, name=name, prices=prices)
        if not name.strip():
            printer.mark_corrupt()
        return printer