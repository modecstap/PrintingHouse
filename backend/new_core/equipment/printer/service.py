"""Printer entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.printer.factory import PrinterFactory
from backend.new_core.equipment.printer.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer.repository import PrinterRepository


__all__ = ["PrinterCatalog"]


class PrinterCatalog:
    """Loads and edits printers."""

    def __init__(
        self,
        printers: PrinterRepository,
        printer_factory: PrinterFactory,
    ) -> None:
        """Remembers the printer store.

        :param printers: the printers.
        :param printer_factory: the printer factory.
        """
        self._printers = printers
        self._printer_factory = printer_factory

    def printers(self) -> tuple[Printer, ...]:
        """Returns every stored printer.

        :return: the tuple[Printer, ...] result.
        """
        return self._printers.take_all()

    def printer(self, printer_id: PrinterID) -> Printer:
        """Returns one printer.

        :param printer_id: id of the printer.

        :raises PrinterNotFound: if there is no printer.

        :return: the Printer result.
        """
        return self._printers.take(printer_id)

    def create_printer(
        self,
        name: str,
        prices: PrinterPrices,
    ) -> PrinterID:
        """Inserts a new printer; the store assigns the id.

        :param name: the name.
        :param prices: the prices.

        :return: the PrinterID result.
        """
        printer = self._printer_factory.new(
            name,
            prices,
        )
        self._printers.save(printer)
        return printer.id

    def replace_printer(
        self,
        printer_id: PrinterID,
        name: str,
        prices: PrinterPrices,
    ) -> None:
        """Overwrites non-id fields of an existing printer after take.

        :param printer_id: id of the printer to update.
        :param name: new display name.
        :param prices: new ink prices.

        :raises PrinterNotFound: if there is no printer with this id.
        """
        entity = self._printers.take(printer_id)
        entity.replace(name, prices)
        self._printers.replace(entity)

    def delete_printer(self, printer_id: PrinterID) -> None:
        """Removes a printer.

        :param printer_id:

        :raises PrinterNotFound: if there is no printer.
        :raises PrinterInUse: if another row still references this printer.
        """
        self._printers.delete(printer_id)