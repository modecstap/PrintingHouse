"""Catalog entities reject a blank name."""

import pytest

from backend.new_core.equipment.printer import PrinterFactory
from backend.new_core.errors import InvalidInput
from backend.test.new_core.in_memory_repositories import InMemoryPrinterRepository
from backend.test.storage.helpers import zero_printer_prices


__all__ = [
    "test_printer_rejects_blank_name",
]


def test_printer_rejects_blank_name():
    """Whitespace-only name raises InvalidInput on new and replace."""
    repo = InMemoryPrinterRepository()
    factory = PrinterFactory(repo)
    prices = zero_printer_prices()

    with pytest.raises(InvalidInput, match="printer: название не задано"):
        factory.new(name="   ", prices=prices)

    printer = factory.new(name="ok", prices=prices)
    with pytest.raises(InvalidInput, match="printer: название не задано"):
        printer.replace("   ", prices)