"""One printed part of a product: specification, count, and production."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.sheet import Sheet
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.page_specification import PageSpecification
from backend.new_core.print_run.imposition import Imposition


__all__ = ["Part"]


@dataclass(frozen=True, slots=True)
class Part:
    """Value Object. One printed part: specification, copy count,
    press sheet, and finishing operations.
    """

    specification: PageSpecification
    count: int
    need_spacing: bool
    press_sheet: Sheet
    operations: tuple[RunOperation, ...]

    @property
    def imposition(self) -> Imposition:
        """Layout of the finished format on the press sheet.

        :return: the Imposition result.
        """
        return Imposition(
            target=self.specification.target,
            press_sheet=self.press_sheet,
            edges=self.specification.edges,
        )

    def __post_init__(self) -> None:
        """Rejects a part that cannot be imposed or is inconsistent.

        :raises InvalidInput: if the imposition does not fit, count is
            below zero, the press sheet paper does not match the
            specification, or the operations do not match the specification.
        """
        Imposition(
            target=self.specification.target,
            press_sheet=self.press_sheet,
            edges=self.specification.edges,
        )
        reasons: list[str] = []
        if self.count < 0:
            reasons.append(
                f"количество меньше 0, количество={self.count}",
            )

        self._check_paper_match(reasons)
        self._check_density_match(reasons)

        reasons.extend(_operation_reasons(self.specification, self.operations))
        if reasons:
            raise InvalidInput(
                subject="Part",
                reason=reasons,
            )

    def _check_density_match(self, reasons):
        sheet_density = self.press_sheet.paper.density
        spec_density = self.specification.paper_density
        if sheet_density != spec_density:
            reasons.append(
                "плотность бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_density.value} г/м², "
                f"лист={sheet_density.value} г/м²",
            )

    def _check_paper_match(self, reasons) -> bool:
        sheet_type = self.press_sheet.paper.type
        spec_type = self.specification.paper_type
        if sheet_type != spec_type:
            reasons.append(
                "тип бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_type.value}, лист={sheet_type.value}",
            )


def _operation_reasons(
    specification: PageSpecification,
    operations: tuple[RunOperation, ...],
) -> list[str]:
    """Collects every operation mismatch for one part.

    :param specification: the specification.
    :param operations: the operations.

    :return: the list[str] result.
    """
    prints = laminates = cuts = die_cuts = 0
    for operation in operations:
        if isinstance(operation, Print):
            prints += 1
        elif isinstance(operation, Laminate):
            laminates += 1
        elif isinstance(operation, Cut):
            cuts += 1
        elif isinstance(operation, DieCut):
            die_cuts += 1
    reasons: list[str] = []
    if prints == 0:
        reasons.append("нет печати")
    elif prints > 1:
        reasons.append(f"печатей больше одной, печатей={prints}")
    if laminates > 1:
        reasons.append(f"ламинаций больше одной, ламинаций={laminates}")
    needs_laminate = specification.lamination in (
        Lamination.ONE_ZERO,
        Lamination.ONE_ONE,
    )
    if specification.lamination is Lamination.DONT and laminates:
        reasons.append("при ламинации «Нет» операции ламинации нет")
    if needs_laminate and laminates == 0:
        reasons.append("нет ламинации")
    if cuts > 1:
        reasons.append(f"резок больше одной, резок={cuts}")
    if die_cuts > 1:
        reasons.append(f"высечек больше одной, высечек={die_cuts}")
    if not specification.die_cut and die_cuts:
        reasons.append("при высечке «Нет» операции высечки нет")
    if specification.die_cut and die_cuts == 0:
        reasons.append("при высечке «Да» нет оператора")
    return reasons
