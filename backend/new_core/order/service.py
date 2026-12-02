"""Use cases that quote, save, list, and price orders."""

from __future__ import annotations

from backend.new_core.pricing import (
    Accountant,
    BindingEstimateFactory,
    OrderReport,
    PricingStrategyFactory,
    RunEstimate,
)
from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import (
    Order,
    OrderContent,
    OrderID,
    require_order_count,
)
from backend.new_core.equipment.cutter.repository import CutterRepository
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.product import PageSpecification, Product
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.reference.repository import ReferenceRepository
from backend.new_core.order.unit_of_work import OrderUnitOfWork
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.values.percent import Percent

__all__ = [
    "OrderIdAllocationFailed",
    "OrderReferenced",
    "OrderService",
]

_MAX_ORDER_ID_ATTEMPTS = 3


class OrderIdAllocationFailed(Exception):
    """Reports that save exhausted occupied-id retries."""

    def __init__(self, last_occupied: OrderID) -> None:
        """Initializes this instance.

        :param last_occupied: the last occupied.
        """
        super().__init__(
            f"save: не удалось выделить id заказа за {_MAX_ORDER_ID_ATTEMPTS} "
            f"попытки, id={last_occupied.value}",
        )
        self.last_occupied = last_occupied


class OrderReferenced(Exception):
    """Reports that delete was refused because a reference points at the order."""

    def __init__(self, order_id: OrderID) -> None:
        """Initializes this instance.

        :param order_id: id of the order.
        """
        super().__init__(f"delete: заказ указан в эталоне, id={order_id.value}")
        self.order_id = order_id


class OrderService:
    """Quotes, saves, lists, and builds price reports for orders."""

    def __init__(
        self,
        uow: OrderUnitOfWork,
        order_factory: OrderFactory,
        pricing_factory: PricingStrategyFactory,
        binding_factory: BindingEstimateFactory,
        references: ReferenceRepository,
        cutters: CutterRepository,
    ) -> None:
        """:param uow: the uow.

        :param order_factory: the order factory.
        :param pricing_factory: the pricing factory.
        :param binding_factory: binding estimate factory for the product.
        :param references: reference catalog for delete guard checks.
        :param cutters: cutter catalog for cut stack height on assembly.
        """
        self._uow = uow
        self._order_factory = order_factory
        self._pricing_factory = pricing_factory
        self._binding_factory = binding_factory
        self._references = references
        self._cutters = cutters
        self._print_run_factory = PrintRunFactory(cutters)

    def get_orders(self, limit: int) -> tuple[Order, ...]:
        """Returns the latest orders by id.

        :param limit: the limit.

        :return: the tuple[Order, ...] result.
        """
        return self._uow.orders.take_latest(limit)

    def get_order(self, order_id: OrderID) -> Order:
        """Returns the order with this id.

        :param order_id: id of the order.

        :raises OrderNotFound: if the order does not exist.

        :return: the Order result.
        """
        return self._uow.orders.take(order_id)

    def order_report(self, order_id: OrderID) -> OrderReport:
        """Prices the order after tax compensation.

        :param order_id: id of the order.

        :raises OrderNotFound: if the order does not exist.
        :raises CatalogNotFound: if a catalog id from a run or binding is missing.
        :raises InvalidInput: if a strip spring is shorter than the binding.

        :return: the OrderReport result.
        """
        order = self._uow.orders.take(order_id)
        binding_estimate = self._binding_factory.for_product(
            order.product, order.count
        )
        parts_markup = order.product.parts_markup
        estimates = tuple(
            self._run_estimate(run, parts_markup)
            for run in order.print_runs
        )
        return Accountant().order_report(
            order, estimates, binding_estimate=binding_estimate
        )

    def quote(
            self,
            product: Product,
            productions: dict[PageSpecification, PageOperations],
            count: int,
    ) -> OrderReport:
        """Prices the product without persisting an order.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.

        :raises CatalogNotFound: if a catalog id is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.

        :return: the OrderReport result.
        """
        order = self._order_factory.create(product, count)
        self._assemble(order, productions)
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

    def save(
            self,
            product: Product,
            productions: dict[PageSpecification, PageOperations],
            count: int,
            description: str = "",
    ) -> OrderID:
        """Persists the order and one print run per page specification.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.
        :param description: the description.

        :raises OrderIdAllocationFailed: after three occupied order ids.
        :raises CatalogNotFound: if a catalog id is missing.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.
        :raises RuntimeError: when the operation fails.

        :return: the OrderID result.
        """
        self._binding_factory.for_product(product, count)
        last_occupied: OrderIdOccupied | None = None
        for _ in range(_MAX_ORDER_ID_ATTEMPTS):
            try:
                def work() -> OrderID:
                    """Handles work.

                    :return: the OrderID result.
                    """
                    order = self._order_factory.create(product, count,
                                                       description)
                    self._assemble(order, productions)
                    self._uow.orders.save(order)
                    return order.id

                return self._uow.transaction(work)
            except OrderIdOccupied as exc:
                last_occupied = exc
        if last_occupied is None:
            raise RuntimeError("save exhausted retries without OrderIdOccupied")
        raise OrderIdAllocationFailed(last_occupied.order_id) from last_occupied

    def replace(
        self,
        order_id: OrderID,
        content: OrderContent,
    ) -> OrderID:
        """Replaces an existing order and its print runs.

        :param order_id: id of the order.
        :param content: the content.

        :raises OrderNotFound: if the order does not exist.
        :raises CatalogNotFound: if a catalog id is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.
        :raises InvalidInput: if the product or run data is invalid,
            including a strip spring shorter than the binding.

        :return: the OrderID result.
        """
        require_order_count(content.count)
        self._binding_factory.for_product(content.product, content.count)

        def work() -> OrderID:
            """Handles work.

            :return: the OrderID result.
            """
            existing = self._uow.orders.take(order_id)
            existing.product = content.product
            existing.count = content.count
            existing.description = content.description
            self._assemble(existing, content.productions)
            self._uow.orders.replace(existing)
            return order_id

        return self._uow.transaction(work)

    def delete(self, order_id: OrderID) -> None:
        """Removes the order when no reference points at it.

        :param order_id: id of the order.

        :raises OrderReferenced: if a reference uses this order id.
        :raises OrderNotFound: if the order does not exist.
        """
        def work() -> None:
            for reference in self._references.all():
                if reference.order_id == order_id:
                    raise OrderReferenced(order_id)
            self._uow.orders.delete(order_id)

        self._uow.transaction(work)

    def _assemble(
        self,
        order: Order,
        productions: dict[PageSpecification, PageOperations],
    ) -> None:
        """Builds print runs on the order from page operations.

        :param order: the order.
        :param productions: page operations per specification.
        """
        runs = self._print_run_factory.assemble_print_runs(order, productions)
        order.adopt_print_runs(runs)

    def _run_estimate(
            self,
            run: PrintRun,
            parts_markup: Percent) -> RunEstimate:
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
        return RunEstimate.create(
            strategies, run=run, parts_markup=parts_markup)
