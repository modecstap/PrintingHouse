"""Printer catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.printer.printer import Printer, PrinterID

__all__ = [
    "PrinterIdOccupied",
    "PrinterNotFound",
    "PrinterInUse",
    "PrinterRepository",
]

PrinterStoreOperation = Literal["save"]


class PrinterIdOccupied(CatalogIdOccupied):
    """Reports that a printer id is already stored."""

    def __init__(
        self,
        operation: PrinterStoreOperation,
        printer_id: PrinterID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param printer_id: id of the printer.
        """
        super().__init__(
            f"{operation}: принтер уже есть, id={printer_id.value}",
        )


class PrinterNotFound(CatalogNotFound):
    """Reports that there is no printer with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        printer_id: PrinterID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param printer_id: id of the printer.
        """
        super().__init__(f"{operation}: принтера нет, id={printer_id.value}")




class PrinterInUse(StillReferenced):
    """Reports that another row still references this printer."""

    def __init__(self, printer_id: PrinterID) -> None:
        """Builds the repository error text.

        :param printer_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: принтер используется, id={printer_id.value}")


class PrinterRepository(EntityRepository[Printer, PrinterID], Protocol):
    """Entity repository. Loads and stores printers by identity."""

    def take(self, printer_id: PrinterID) -> Printer:
        """Returns the printer with this id.

        :param printer_id: id of the printer.

        :raises PrinterNotFound: if there is no printer.
        :raises PrinterInUse: if another row still references this printer.
"""
        ...

    def take_all(self) -> tuple[Printer, ...]:
        """Returns every stored printer.
"""
        ...

    def next_id(self) -> PrinterID:
        """Returns the next printer id from the store sequence.
"""
        ...

    def save(self, printer: Printer) -> None:
        """Stores the printer under its id.

        :param printer:

        :raises PrinterIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, printer: Printer) -> None:
        """Overwrites non-id fields of an existing printer.

        :param printer:

        :raises PrinterNotFound: if there is no printer with this id.
        """
        ...

    def delete(self, printer_id: PrinterID) -> None:
        """Removes the printer with this id.

        :param printer_id:

        :raises PrinterNotFound: if there is no printer.
        :raises PrinterInUse: if another row still references this catalog row.
        """
        ...
