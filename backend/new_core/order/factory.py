"""Builds orders with ids from the store."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime

from backend.new_core.operations import PageOperations, RunOperation
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print
from backend.new_core.order.order import Order, OrderID, require_order_count
from backend.new_core.order.print_run.factory import PrintRunFactory, PrintRunRecord
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.order.repository import OrderRepository
from backend.new_core.product import PageSpecification, Product


__all__ = ["OrderFactory"]


def _operation_types(operations: Mapping[RunOperation, int]) -> list[type]:
    return [type(operation) for operation in operations]


def _run_record_is_corrupt(record: PrintRunRecord) -> bool:
    if record.page_needed < 0 or record.page_needed == 0:
        return True
    op_types = _operation_types(record.operations)
    if len(op_types) != len(set(op_types)):
        return True
    for operation, times in record.operations.items():
        if times < 1:
            return True
        if isinstance(operation, Print):
            if record.chroma is None:
                return True
            if operation.sheet != record.imposition.press_sheet:
                return True
        elif isinstance(operation, Laminate) and record.lamination is None:
            return True
    return False


def _rehydrate_is_corrupt(
    product: Product,
    count: int,
    records: Sequence[PrintRunRecord],
) -> bool:
    if count < 1:
        return True
    if len(records) != len(product.pages):
        return True
    return any(_run_record_is_corrupt(record) for record in records)


class OrderFactory:
    """Allocates order ids and builds or rehydrates orders."""

    def __init__(
        self,
        orders: OrderRepository,
        print_runs: PrintRunFactory,
    ) -> None:
        """Initializes this instance.

        :param orders: order id peek and persistence port.
        :param print_runs: assembles print runs for new and replace.
        """
        self._orders = orders
        self._print_runs = print_runs

    def new(
        self,
        product: Product,
        productions: Mapping[PageSpecification, PageOperations],
        count: int,
        description: str = "",
    ) -> Order:
        """Builds a new order with assembled print runs and a peeked order id.

        :param product: the product.
        :param productions: how each page specification is produced.
        :param count: the copy count.
        :param description: the description.

        :raises InvalidInput: if count or print-run assembly is invalid.

        :return: a complete order ready to save.
        """
        require_order_count(count)
        order_id = self._orders.next_id()
        runs, next_run_id = self._print_runs.assemble_print_runs(
            product,
            count,
            productions,
            starting_run_id=0,
        )
        return Order(
            id=order_id,
            product=product,
            count=count,
            description=description,
            created_at=datetime.now(UTC),
            print_runs=runs,
            next_print_run_id=next_run_id,
        )

    def assemble_runs(
        self,
        product: Product,
        count: int,
        productions: Mapping[PageSpecification, PageOperations],
        starting_run_id: int,
    ) -> tuple[tuple[PrintRun, ...], int]:
        """Delegates print-run assembly for replace without allocating an order id.

        :param product: the product.
        :param count: the copy count.
        :param productions: how each page specification is produced.
        :param starting_run_id: first local print run id to assign.

        :raises InvalidInput: if production keys do not match product pages.

        :return: assembled print runs and the next free local id.
        """
        return self._print_runs.assemble_print_runs(
            product,
            count,
            productions,
            starting_run_id=starting_run_id,
        )

    @classmethod
    def rehydrate(
        cls,
        id: OrderID,  # pylint: disable=redefined-builtin
        product: Product,
        count: int,
        description: str,
        created_at: datetime,
        next_print_run_id: int,
        runs: Sequence[PrintRunRecord],
    ) -> Order:
        """Rebuilds an order from persisted records without allocating ids.

        :param id: stored order id.
        :param product: the product.
        :param count: stored copy count.
        :param description: stored description.
        :param created_at: stored creation time.
        :param next_print_run_id: stored next local print-run id.
        :param runs: persisted print-run records in product page order.

        :return: the order, marked corrupt when birth invariants fail.
        """
        print_runs = tuple(
            PrintRunFactory.rehydrate_run(record) for record in runs
        )
        order = Order(
            id=id,
            product=product,
            count=count,
            description=description,
            created_at=created_at,
            print_runs=print_runs,
            next_print_run_id=next_print_run_id,
        )
        if _rehydrate_is_corrupt(product, count, runs):
            order.mark_corrupt()
        return order