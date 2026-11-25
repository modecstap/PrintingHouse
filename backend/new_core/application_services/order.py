"""Use cases that quote, save, list, and price orders."""

from __future__ import annotations

from backend.new_core.accountant.accountant import Accountant
from backend.new_core.accountant.order_report import OrderReport
from backend.new_core.accountant.pricing.factory import PricingStrategyFactory
from backend.new_core.accountant.run_estimate import RunEstimate
from backend.new_core.materials.spring import Spring
from backend.new_core.materials.spring_repository import SpringRepository
from backend.new_core.order.binding import SpiralBinding
from backend.new_core.order.factory import OrderFactory
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.production import ProductionSetup
from backend.new_core.page_specification import PageSpecification
from backend.new_core.order.repository import OrderIdOccupied
from backend.new_core.application_services.unit_of_work import OrderUnitOfWork
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.values.percent import Percent

__all__ = [
    "OrderIdAllocationFailed",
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


class OrderService:
    """Quotes, saves, lists, and builds price reports for orders."""

    def __init__(
        self,
        uow: OrderUnitOfWork,
        order_factory: OrderFactory,
        pricing_factory: PricingStrategyFactory,
        springs: SpringRepository,
    ) -> None:
        """:param uow: the uow.

        :param order_factory: the order factory.
        :param pricing_factory: the pricing factory.
        :param springs: spring catalog for spiral binding material.
        """
        self._uow = uow
        self._order_factory = order_factory
        self._pricing_factory = pricing_factory
        self._springs = springs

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
        :raises CatalogNotFound: if a catalog id from a run operation is missing.

        :return: the OrderReport result.
        """
        order = self._uow.orders.take(order_id)
        spring = self._spring_for(order.product)
        parts_markup = order.product.parts_markup
        estimates = tuple(
            self._run_estimate(run, parts_markup)
            for run in order.print_runs
        )
        return Accountant().order_report(order, estimates, spring=spring)

    def quote(
            self,
            product: Product,
            productions: dict[PageSpecification, ProductionSetup],
            count: int,
    ) -> OrderReport:
        """Prices the product without persisting an order.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.

        :raises CatalogNotFound: if a catalog id is missing.
        :raises UnsupportedRunOperation: if an operation type is not supported.
        :raises InvalidInput: if the product or run data is invalid.

        :return: the OrderReport result.
        """
        order = self._order_factory.create(product, count)
        order.produce(productions)
        spring = self._spring_for(order.product)
        parts_markup = order.product.parts_markup
        estimates = tuple(
            self._run_estimate(run, parts_markup) for run in order.print_runs
        )
        return Accountant().order_report(order, estimates, spring=spring)

    def save(
            self,
            product: Product,
            productions: dict[PageSpecification, ProductionSetup],
            count: int,
            description: str = "",
    ) -> OrderID:
        """Persists the order and one print run per page specification.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the count.
        :param description: the description.

        :raises OrderIdAllocationFailed: after three occupied order ids.
        :raises InvalidInput: if the product or run data is invalid.
        :raises RuntimeError: when the operation fails.

        :return: the OrderID result.
        """
        self._spring_for(product)
        last_occupied: OrderIdOccupied | None = None
        for _ in range(_MAX_ORDER_ID_ATTEMPTS):
            try:
                def work() -> OrderID:
                    """Handles work.

                    :return: the OrderID result.
                    """
                    order = self._order_factory.create(product, count,
                                                       description)
                    order.produce(productions)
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
        :raises InvalidInput: if the product or run data is invalid.

        :return: the OrderID result.
        """
        self._spring_for(content.product)

        def work() -> OrderID:
            """Handles work.

            :return: the OrderID result.
            """
            existing = self._uow.orders.take(order_id)
            existing.product = content.product
            existing.count = content.count
            existing.description = content.description
            existing.produce(content.productions)
            self._uow.orders.replace(existing)
            return order_id

        return self._uow.transaction(work)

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
            for operation in run.production.operations()
        ]
        return RunEstimate.create(
            strategies, run=run, parts_markup=parts_markup)

    def _made_run_for_order(
        self,
        order: Order,
        productions: dict[PageSpecification, ProductionSetup],
    ) -> tuple[PrintRun, ...]:
        """Builds one print run per page and stores it on the order.

        :param order: the order.
        :param productions: how each page specification is produced.

        :return: the tuple[PrintRun, ...] result.
        """
        order.produce(productions)
        return tuple(order.print_runs)

    def _spring_for(self, product: Product) -> Spring | None:
        """Loads the catalog spring when the product uses spiral binding.

        :param product: the product.

        :raises CatalogNotFound: when ``spring_id`` is missing from the catalog.

        :return: the catalog spring, or ``None`` when binding is absent or not spiral.
        """
        binding = product.binding
        if binding is None:
            return None
        if isinstance(binding, SpiralBinding):
            return self._springs.take(binding.spring_id)
        return None
