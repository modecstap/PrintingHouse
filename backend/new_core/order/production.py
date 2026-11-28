"""How one page specification is printed, laminated, die-cut, and cut."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.page_specification import PageSpecification
from backend.new_core.order.print_run.imposition import Imposition
from backend.new_core.order.spread import Spread


__all__ = [
    "ProductionSetup",
]


@dataclass(frozen=True, slots=True)
class ProductionSetup:  # pylint: disable=too-few-public-methods
    """Equipment and materials that produce one page specification.

    Laminate, die cut, and cut are absent when that finishing step is not
    used. Print is always present and carries the press sheet.
    """

    print: Print  # pylint: disable=redefined-builtin
    laminate: Laminate | None = None
    die_cut: DieCut | None = None
    cut: Cut | None = None

    def operations(self) -> tuple[RunOperation, ...]:
        """Returns the operations that are actually used, print first.

        :return: the tuple[RunOperation, ...] result.
        """
        used: list[RunOperation] = [self.print]
        if self.laminate is not None:
            used.append(self.laminate)
        if self.die_cut is not None:
            used.append(self.die_cut)
        if self.cut is not None:
            used.append(self.cut)
        return tuple(used)


    def satisfy(
            self,
            specification: PageSpecification,
            spread: Spread,
    ) -> None:
        """Rejects a setup that cannot produce this specification.

        :param specification: the specification.
        :param spread: the same imposition cell the print run will use.

        :raises InvalidInput: if the imposition does not fit, the press sheet
            paper does not match, or finishing does not match the specification.
        """
        Imposition(
            spread=spread,
            press_sheet=self.print.sheet,
            edges=specification.edges,
        )

        reasons: list[str] = []
        self.check_paper_type(reasons, specification)
        self.check_paper_density(reasons, specification)
        self.check_operations_accordance(reasons, specification)

        if reasons:
            raise InvalidInput(subject="ProductionSetup", reason=reasons)

    def check_operations_accordance(self, reasons, specification):
        needs_laminate = specification.lamination in (
            Lamination.ONE_ZERO,
            Lamination.ONE_ONE,
        )
        if specification.lamination is Lamination.DONT and self.laminate is not None:
            reasons.append("при ламинации «Нет» операции ламинации нет")
        if needs_laminate and self.laminate is None:
            reasons.append("нет ламинации")
        if not specification.die_cut and self.die_cut is not None:
            reasons.append("при высечке «Нет» операции высечки нет")
        if specification.die_cut and self.die_cut is None:
            reasons.append("при высечке «Да» нет оператора")

    def check_paper_density(self, reasons, specification):
        sheet_density = self.print.sheet.paper.density
        spec_density = specification.paper_density
        if sheet_density != spec_density:
            reasons.append(
                "плотность бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_density.value} г/м², "
                f"лист={sheet_density.value} г/м²",
            )

    def check_paper_type(self, reasons, specification):
        sheet_type = self.print.sheet.paper.type
        spec_type = specification.paper_type
        if sheet_type != spec_type:
            reasons.append(
                "тип бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_type.value}, лист={sheet_type.value}",
            )
