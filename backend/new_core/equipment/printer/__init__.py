"""Press equipment catalog."""

from backend.new_core.equipment.printer.factory import PrinterFactory
from backend.new_core.equipment.printer.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer.repository import (
    PrinterIdOccupied,
    PrinterNotFound,
    PrinterRepository,
)
from backend.new_core.equipment.printer.service import PrinterCatalog


__all__ = [
    "Printer",
    "PrinterCatalog",
    "PrinterFactory",
    "PrinterID",
    "PrinterIdOccupied",
    "PrinterNotFound",
    "PrinterPrices",
    "PrinterRepository",
]