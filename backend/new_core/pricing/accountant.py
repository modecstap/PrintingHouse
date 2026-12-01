"""Prices a press target, a block, a product, and an order."""

from __future__ import annotations

from collections.abc import Sequence

from backend.new_core.order.order import Order
from backend.new_core.pricing.binding.estimate import BindingEstimate
from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.pricing.order_report import OrderReport
from backend.new_core.pricing.run_estimate import RunEstimate
from backend.new_core.product import Product
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent


__all__ = [
    "TAX_COMPENSATION_FACTOR",
    "Accountant",
]

TAX_COMPENSATION_FACTOR = Percent(93)


class Accountant:
    """Turns runs and additional work into cost and order reports."""


    def product_cost_report(
            self,
            product: Product,
            estimates: Sequence[RunEstimate],
            *,
            binding_estimate: BindingEstimate,
    ) -> CostReport:
        """Returns the sum of the page costs and the additional work.

        :param product: the product. Each block cost is the page report
            times how many printed pieces that block contains.
        :param estimates: the estimates.
        :param binding_estimate: binding cost for one product, including
            a zero estimate when the product has no binding.

        :return: the CostReport result.
        """
        total_report = CostReport.zero()

        for (specification, _), estimate in zip(
                product.pages.items(),
                estimates,
                strict=True,
        ):
            total_report += (
                estimate.page_report()
                * product.printed_pieces(specification)
            )

        binding_report = binding_estimate.cost_report()
        if product.binding is not None:
            binding_report = binding_report.apply_markup(product.binding_markup)
        total_report += binding_report

        for work in product.operations:
            priced = CostReport(
                material=Money.zero(),
                startup=Money.zero(),
                work=work.price,
                markup=Money.zero(),
            )
            total_report += priced.apply_markup(work.markup)
        return total_report

    def order_cost_report(
            self,
            estimates: Sequence[RunEstimate],
            order: Order,
            *,
            binding_estimate: BindingEstimate,
    ) -> CostReport:
        """Returns the product report times the order count.

        :param estimates: the estimates.
        :param order: the order whose count scales the report.
        :param binding_estimate: binding cost for one product.

        :return: the CostReport result.
        """
        report = self.product_cost_report(
            order.product,
            estimates,
            binding_estimate=binding_estimate,
        )
        return report * order.count

    def order_report(
            self,
            order: Order,
            estimates: Sequence[RunEstimate],
            *,
            binding_estimate: BindingEstimate,
    ) -> OrderReport:
        """Returns the priced order after tax compensation.

        :param order: the order whose product work and count are priced.
        :param estimates: the estimates.
        :param binding_estimate: binding cost for one product.

        :return: the OrderReport result.
        """
        product_report = self.product_cost_report(
            order.product,
            estimates,
            binding_estimate=binding_estimate,
        )
        product_report = product_report * TAX_COMPENSATION_FACTOR.compensation()

        order_report = product_report * order.count
        impositions = tuple(
            estimate.targets_on_imposition() for estimate in estimates
        )
        income = Money(
            order_report.total().amount - order_report.cost_price().amount
        )

        return OrderReport(
            product_price=product_report.total(),
            order_price=order_report.total(),
            income=income,
            impositions=impositions,
        )
