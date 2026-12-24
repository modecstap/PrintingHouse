"""Adapter that implements the order-owned pricing port."""

from __future__ import annotations

from backend.new_core.order import Order, require_order_count
from backend.new_core.order.print_run import PrintRun
from backend.new_core.pricing.accountant import Accountant
from backend.new_core.pricing.binding import BindingEstimateFactory
from backend.new_core.pricing.factory import PricingStrategyFactory
from backend.new_core.pricing.order_report import OrderReport
from backend.new_core.pricing.run_estimate import RunEstimate
from backend.new_core.product import Product
from backend.new_core.values import Percent


__all__ = ["OrderPricing"]


class OrderPricing:
    """Builds run estimates and delegates order reports to :class:`Accountant`."""

    def __init__(
        self,
        pricing_factory: PricingStrategyFactory,
        binding_factory: BindingEstimateFactory,
    ) -> None:
        """:param pricing_factory: strategy factory for run operations.
        :param binding_factory: binding estimate factory for the product.
        """
        self._pricing_factory = pricing_factory
        self._binding_factory = binding_factory

    def check_binding(self, product: Product, count: int) -> None:
        """Validates order count and binding material for the product.

        :param product: the product.
        :param count: the count.

        :raises InvalidInput: if the count or binding is invalid.
        """
        require_order_count(count)
        self._binding_factory.for_product(product, count)

    def report(self, order: Order) -> OrderReport:
        """Prices the order after tax compensation.

        :param order: the order.

        :raises CatalogNotFound: if a catalog id from a run or binding is missing.
        :raises InvalidInput: if a strip spring is shorter than the binding.
        :raises UnsupportedRunOperation: if an operation type is not supported.

        :return: the OrderReport result.
        """
        binding_estimate = self._binding_factory.for_product(
            order.product, order.count
        )
        parts_markup = order.product.parts_markup
        estimates = tuple(
            self._run_estimate(run, parts_markup) for run in order.print_runs
        )
        return Accountant().order_report(
            order, estimates, binding_estimate=binding_estimate
        )

    def _run_estimate(
        self,
        run: PrintRun,
        parts_markup: Percent,
    ) -> RunEstimate:
        """Turns run operations into one run estimate.

        :param run: the run.
        :param parts_markup: the parts markup.

        :raises CatalogNotFound: if a catalog id from an operation is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.

        :return: the RunEstimate result.
        """
        strategies = [
            self._pricing_factory.create(operation, run)
            for operation in run.operations
        ]
        press_sheet = self._pricing_factory.press_sheet_for(run)
        return RunEstimate.create(
            strategies,
            run=run,
            press_sheet=press_sheet,
            parts_markup=parts_markup,
        )