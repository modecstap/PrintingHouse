"""Binding cost for one product as a cost report slice."""

from dataclasses import dataclass

from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.values.money import Money


__all__ = ["BindingEstimate"]


@dataclass(frozen=True, slots=True)
class BindingEstimate:
    """Material, work, and startup of one product's binding, as a cost report."""

    _report: CostReport

    @classmethod
    def create(
        cls,
        *,
        material: Money,
        work: Money,
        startup: Money,
    ) -> "BindingEstimate":
        """Builds the binding slice with zero markup.

        :param material: binding material for one product.
        :param work: binding work for one product.
        :param startup: per-product share of machine startup.

        :return: the BindingEstimate result.
        """
        return cls(
            _report=CostReport(
                material=material,
                work=work,
                startup=startup,
                markup=Money.zero(),
            )
        )

    @classmethod
    def zero(cls) -> "BindingEstimate":
        """Returns a binding slice whose four amounts are zero.

        :return: the BindingEstimate result.
        """
        return cls(_report=CostReport.zero())

    def cost_report(self) -> CostReport:
        """Returns the binding cost report for one product.

        :return: the CostReport result.
        """
        return self._report