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
from backend.new_core.print_run.imposition import Imposition


__all__ = [
    "ProductionSetup",
    "check_production",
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


def check_production(
        specification: PageSpecification,
        setup: ProductionSetup,
) -> None:
    """Rejects a setup that cannot produce this specification.

    :param specification: the specification.
    :param setup: the setup.

    :raises InvalidInput: if the imposition does not fit, the press sheet
        paper does not match, or finishing does not match the specification.
    """
    Imposition(
        target=specification.target,
        press_sheet=setup.print.sheet,
        edges=specification.edges,
    )
    reasons: list[str] = []
    sheet_type = setup.print.sheet.paper.type
    spec_type = specification.paper_type
    if sheet_type != spec_type:
        reasons.append(
            "тип бумаги листа не совпадает со спецификацией, "
            f"спецификация={spec_type.value}, лист={sheet_type.value}",
        )
    sheet_density = setup.print.sheet.paper.density
    spec_density = specification.paper_density
    if sheet_density != spec_density:
        reasons.append(
            "плотность бумаги листа не совпадает со спецификацией, "
            f"спецификация={spec_density.value} г/м², "
            f"лист={sheet_density.value} г/м²",
        )
    needs_laminate = specification.lamination in (
        Lamination.ONE_ZERO,
        Lamination.ONE_ONE,
    )
    if specification.lamination is Lamination.DONT and setup.laminate is not None:
        reasons.append("при ламинации «Нет» операции ламинации нет")
    if needs_laminate and setup.laminate is None:
        reasons.append("нет ламинации")
    if not specification.die_cut and setup.die_cut is not None:
        reasons.append("при высечке «Нет» операции высечки нет")
    if specification.die_cut and setup.die_cut is None:
        reasons.append("при высечке «Да» нет оператора")
    if reasons:
        raise InvalidInput(subject="ProductionSetup", reason=reasons)
