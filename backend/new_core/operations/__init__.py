"""Run operations and per-page production setup."""

from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.production import ProductionSetup
from backend.new_core.operations.run_operation import RunOperation

__all__ = [
    "Cut",
    "DieCut",
    "Laminate",
    "PageOperations",
    "Print",
    "ProductionSetup",
    "RunOperation",
]