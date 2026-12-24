"""One press run for a page specification."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal
from types import MappingProxyType
from typing import TypeVar

from backend.new_core.chroma import Chroma
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition
from backend.new_core.materials.sheet import Sheet
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print
from backend.new_core.operations import RunOperation
from backend.new_core.product import Lamination
from backend.new_core.values import Percent


__all__ = [
    "PrintRunID",
    "PrintRun",
    "press_sheet_count",
    "sheets_in_stack",
    "cut_times",
]


@dataclass(frozen=True, slots=True)
class PrintRunID:
    """Value Object. Stable identifier of one press run."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "print run id",
                f"id меньше 0, id={self.value}",
            )


_WASTE_ALLOWANCE = Percent(3)

_OperationT = TypeVar("_OperationT", bound=RunOperation)

_DUPLICATE_LABELS: dict[type, str] = {
    Print: "печать",
    Laminate: "ламинирование",
    DieCut: "высечка",
    Cut: "резка",
}


def press_sheet_count(page_needed: int, page_on_count: int) -> int:
    """Press sheets with waste, for one imposition layout.

    :param page_needed: finished block sheets to yield.
    :param page_on_count: cells per press sheet.
    :return: the int result.
    """
    sheets = (
        Decimal(page_needed)
        * _WASTE_ALLOWANCE.factor()
        / Decimal(page_on_count)
    ).to_integral_value(rounding=ROUND_CEILING)
    return int(sheets)


def sheets_in_stack(cutter_stack: int, thickness: Decimal) -> int:
    """Sheets per cutter stack lift from stack height and paper thickness.

    :param cutter_stack: maximum stack height in millimeters.
    :param thickness: one sheet thickness in millimeters.
    :return: the int result.
    """
    sheets = (
        Decimal(cutter_stack) / thickness
    ).to_integral_value(rounding=ROUND_CEILING)
    return max(int(sheets), 0)


def cut_times(
    spreads: int,
    cutter_stack: int,
    thickness: Decimal,
    cuts: int,
) -> int:
    """Cut operation count across all press spreads.

    :param spreads: number of press sheets.
    :param cutter_stack: cutter max stack height.
    :param thickness: paper thickness per sheet.
    :param cuts: imposition cuts per lift.
    :return: the int result.
    """
    stack = sheets_in_stack(cutter_stack, thickness)
    if stack <= 0:
        return 0
    lifts = (
        Decimal(spreads) / Decimal(stack)
    ).to_integral_value(rounding=ROUND_CEILING)
    return int(lifts) * cuts


class PrintRun:
    """Entity. A press run identified by PrintRunID within its order."""

    def __init__(
            self,
            id: PrintRunID,  # pylint: disable=redefined-builtin
            imposition: Imposition,
            page_needed: int,
            page_target: Format,
    ) -> None:
        """Initializes this instance.

        :param id: the id.
        :param imposition: how block sheets sit on the press sheet.
        :param page_needed: how many block sheets the run must yield.
        :param page_target: product page size for this run (not the press spread).
        """
        self._id = id
        self._imposition = imposition
        self._page_needed = page_needed
        self._page_target = page_target
        self._operations: dict[RunOperation, int] = {}
        self._chroma: Chroma | None = None
        self._lamination: Lamination | None = None

    @property
    def id(self) -> PrintRunID:
        """Local identifier of this print run within its order."""
        return self._id

    @property
    def imposition(self) -> Imposition:
        """How block sheets sit on the press sheet."""
        return self._imposition

    @property
    def page_needed(self) -> int:
        """How many block sheets the run must yield."""
        return self._page_needed

    @property
    def page_target(self) -> Format:
        """Product page size for this run (not the press spread)."""
        return self._page_target

    @property
    def operations(self) -> MappingProxyType[RunOperation, int]:
        """Recorded operations and their run counts."""
        return MappingProxyType(self._operations)

    @property
    def chroma(self) -> Chroma | None:
        """Ink fill when print was recorded."""
        return self._chroma

    @property
    def lamination(self) -> Lamination | None:
        """Block lamination mode when laminate was recorded."""
        return self._lamination

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PrintRun):
            return NotImplemented
        return self.id == other.id

    def production_count(self, sheet: Sheet) -> int:
        """Returns how many block sheets the run produces.

        :param sheet: catalog press sheet for imposition layout.

        :return: the int result.
        """
        return self.imposition_count(sheet) * self.imposition.page_on_count(sheet)

    def imposition_count(self, sheet: Sheet) -> int:
        """Returns how many press sheets the run prints.

        :param sheet: catalog press sheet for imposition layout.

        :return: the int result.
        """
        return press_sheet_count(
            self.page_needed,
            self.imposition.page_on_count(sheet),
        )

    def print(self, printing: Print, chroma: Chroma, *, sheet: Sheet) -> None:
        """Adds print; spread count is the current imposition count.

        :param printing: printer, operator, and press sheet.
        :param chroma: ink fill for pricing.

        :raises InvalidInput: if the sheet differs or print was already added.
        """
        if printing.sheet != self.imposition.press_sheet:
            raise InvalidInput(
                "print_run",
                "печатный лист не совпадает со сборкой",
            )
        self._chroma = chroma
        self._add(printing, self.imposition_count(sheet))

    def laminate(
            self,
            laminate: Laminate,
            lamination: Lamination,
            *,
            sheet: Sheet,
    ) -> None:
        """Adds lamination for every press spread.

        :param laminate: laminator, operator, and film.
        :param lamination: block lamination mode.

        :raises InvalidInput: if lamination was already added.
        """
        self._lamination = lamination
        self._add(laminate, self.imposition_count(sheet))

    def die_cut(self, die_cut: DieCut, *, sheet: Sheet) -> None:
        """Adds die cut for every press spread.

        :param die_cut: die-cut operator.

        :raises InvalidInput: if die cut was already added.
        """
        self._add(die_cut, self.imposition_count(sheet))

    def cut(self, cut: Cut, cutter_stack: int, *, sheet: Sheet) -> None:
        """Adds cutting from stack height and imposition cuts.

        :param cut: cutter and operator.
        :param cutter_stack: catalog ``Cutter.max_stack``.

        :raises InvalidInput: if cut was already added.
        """
        times = cut_times(
            self.imposition_count(sheet),
            cutter_stack,
            self.imposition.thickness(sheet),
            self.imposition.cuts(sheet),
        )
        self._add(cut, times)

    def _apply_stored_operation(
            self,
            operation: RunOperation,
            times: int,
            *,
            chroma: Chroma | None = None,
            lamination: Lamination | None = None,
    ) -> None:
        """Records one persisted operation without birth-time validation.

        :param operation: the operation value object.
        :param times: persisted run count.
        :param chroma: required when restoring print.
        :param lamination: required when restoring laminate.

        :raises InvalidInput: if print or laminate is missing required metadata.
        """
        if isinstance(operation, Print):
            if chroma is None:
                raise InvalidInput(
                    "print_run",
                    "для печати нужна хрома",
                )
            self._chroma = chroma
        elif isinstance(operation, Laminate):
            if lamination is None:
                raise InvalidInput(
                    "print_run",
                    "для ламинации нужен режим ламинации",
                )
            self._lamination = lamination
        self._operations[operation] = times

    def _add(self, operation: _OperationT, times: int) -> None:
        """Records one operation and its count.

        :param operation: the operation instance.
        :param times: how many times it runs across the job.

        :raises InvalidInput: on duplicate type or invalid times.
        """
        operation_type = type(operation)
        for existing in self._operations:
            if type(existing) is operation_type:
                label = _DUPLICATE_LABELS.get(
                    operation_type,
                    "операция",
                )
                raise InvalidInput(
                    "print_run",
                    f"{label} уже добавлена",
                )
        if times < 1:
            raise InvalidInput(
                "print_run",
                f"количество операций меньше 1, количество={times}",
            )
        self._operations[operation] = times