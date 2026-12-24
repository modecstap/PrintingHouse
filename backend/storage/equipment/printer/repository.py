"""SQL implementation of ``PrinterRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer.factory import PrinterFactory
from backend.new_core.equipment.printer import (
    PrinterIdOccupied,
    PrinterNotFound, PrinterInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.equipment.printer.row import new_printer_row
from backend.storage.equipment.printer.tables import PrinterRow


__all__ = ["SqlPrinterRepository"]

class SqlPrinterRepository:
    """Loads and stores printers in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, printer_id: PrinterID) -> Printer:
        """Returns the printer with this id.

        :param printer_id: id of the printer.

        :raises PrinterNotFound: if there is no printer.

        :return: the Printer result.
        """
        row = self._session.get(PrinterRow, printer_id.value)
        if row is None:
            raise PrinterNotFound("take", printer_id)
        return self._printer_from_row(printer_id, row)

    def take_all(self) -> tuple[Printer, ...]:
        """Returns every stored printer.

        :return: the tuple[Printer, ...] result.
        """
        stmt = select(PrinterRow).order_by(PrinterRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._printer_from_row(PrinterID(row.id), row) for row in rows
        )

    def next_id(self) -> PrinterID:
        """Returns the next printer id from the store sequence.

        :return: the PrinterID result.
        """
        value = self._session.execute(
            text("SELECT nextval('printer_id_seq')"),
        ).scalar_one()
        return PrinterID(int(value))

    def save(self, printer: Printer) -> None:
        """Stores the printer under its id.

        :param printer:

        :raises PrinterIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(new_printer_row(printer))
            self._session.flush()
        except IntegrityError as exc:
            raise PrinterIdOccupied("save", printer.id) from exc

    def replace(self, printer: Printer) -> None:
        """Overwrites non-id fields of an existing printer.

        :param printer:

        :raises PrinterNotFound: if there is no printer with this id.
        """
        row = self._session.get(PrinterRow, printer.id.value)
        if row is None:
            raise PrinterNotFound("replace", printer.id)
        row.name = printer.name
        row.startup = printer.prices.startup.amount
        row.cyan = printer.prices.cyan.amount
        row.magenta = printer.prices.magenta.amount
        row.yellow = printer.prices.yellow.amount
        row.black = printer.prices.black.amount
        self._session.flush()

    def delete(self, printer_id: PrinterID) -> None:
        """Removes the printer with this id.

        :param printer_id:

        :raises PrinterNotFound: if there is no printer.
        """
        row = self._session.get(PrinterRow, printer_id.value)
        if row is None:
            raise PrinterNotFound("delete", printer_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, PrinterInUse(printer_id))

    @staticmethod
    def _printer_from_row(printer_id: PrinterID, row: PrinterRow) -> Printer:
        """Handles printer from row.

        :param printer_id: id of the printer.
        :param row: the row.

        :return: the Printer result.
        """
        return PrinterFactory.rehydrate(
            printer_id,
            row.name,
            PrinterPrices(
                startup=Money(row.startup),
                cyan=Money(row.cyan),
                magenta=Money(row.magenta),
                yellow=Money(row.yellow),
                black=Money(row.black),
            ),
        )
