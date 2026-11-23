"""SQL implementation of ``OrderRepository``."""

from __future__ import annotations

from sqlalchemy import delete, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.new_core.order.additional_work import AdditionalWork
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.production import ProductionSetup
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.page_specification import PageSpecification
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.storage.print_run.repository import SqlPrintRunRepository
from backend.storage.print_run.tables import PrintRunIdCounterRow
from backend.storage.order.tables import (
    OrderAdditionalWorkRow,
    OrderBlockRow,
    OrderRow,
)
from backend.storage.part.mapping import load_page, persist_page
from backend.storage.part.tables import PartRow


__all__ = ["SqlOrderRepository"]

class SqlOrderRepository:
    """Persists customer orders in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, order_id: OrderID) -> Order:
        """Returns the order with this id.

        :param order_id: id of the order.

        :raises OrderNotFound: if there is no order.

        :return: the Order result.
        """
        row = self._session.get(OrderRow, order_id.value)
        if row is None:
            raise OrderNotFound("take", order_id)
        return self._order_from_rows(order_id, row)

    def generate_id(self) -> OrderID:
        """Returns the next order id from the store sequence.

        :return: the OrderID result.
        """
        value = self._session.execute(
            text("SELECT nextval('order_id_seq')"),
        ).scalar_one()
        return OrderID(int(value))

    def save(self, order: Order) -> None:
        """Stores the order under its id.

        :param order:

        :raises OrderIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                OrderRow(
                    id=order.id.value,
                    count=order.count,
                    parts_markup=order.product.parts_markup.value,
                    description=order.description,
                    created_at=order.created_at,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise OrderIdOccupied("save", order.id) from exc

        for position, work in enumerate(order.product.operations):
            self._session.add(
                OrderAdditionalWorkRow(
                    order_id=order.id.value,
                    position=position,
                    name=work.name,
                    price=work.price.amount,
                    description=work.description,
                    markup=work.markup.value,
                ),
            )

        self._save_pages(order)
        SqlPrintRunRepository(self._session).save_all_for_order(
            order.id, tuple(order.print_runs),
        )
        self._sync_print_run_id_counter(order)

    def replace(self, order: Order) -> None:
        """Overwrites an existing order and its product graph.

        :param order:

        :raises OrderNotFound: if there is no order with this id.
        """
        row = self._session.get(OrderRow, order.id.value)
        if row is None:
            raise OrderNotFound("replace", order.id)

        row.count = order.count
        row.parts_markup = order.product.parts_markup.value
        row.description = order.description

        self._session.execute(
            delete(OrderAdditionalWorkRow).where(
                OrderAdditionalWorkRow.order_id == order.id.value,
            ),
        )

        part_ids = self._session.execute(
            select(OrderBlockRow.part_id).where(
                OrderBlockRow.order_id == order.id.value,
            ),
        ).scalars().all()

        self._session.execute(
            delete(OrderBlockRow).where(
                OrderBlockRow.order_id == order.id.value,
            ),
        )
        for part_id in part_ids:
            self._session.execute(delete(PartRow).where(PartRow.id == part_id))

        for position, work in enumerate(order.product.operations):
            self._session.add(
                OrderAdditionalWorkRow(
                    order_id=order.id.value,
                    position=position,
                    name=work.name,
                    price=work.price.amount,
                    description=work.description,
                    markup=work.markup.value,
                ),
            )

        self._save_pages(order)
        SqlPrintRunRepository(self._session).save_all_for_order(
            order.id, tuple(order.print_runs),
        )
        self._sync_print_run_id_counter(order)

    def _save_pages(self, order: Order) -> None:
        """Writes one page row for each page specification.

        :param order: the order.
        """
        for position, (spec, page_count) in enumerate(order.product.pages.items()):
            part_id = persist_page(
                self._session,
                spec,
                page_count,
                self._production_for_page(order, spec),
            )
            self._session.add(
                OrderBlockRow(
                    order_id=order.id.value,
                    position=position,
                    part_id=part_id,
                ),
            )

    def take_latest(self, limit: int) -> tuple[Order, ...]:
        """Returns stored orders with the largest ids first.

        :param limit: maximum row count. Zero: an empty tuple.

        :return: the tuple[Order, ...] result.
        """
        if limit <= 0:
            return ()
        stmt = (
            select(OrderRow)
            .order_by(OrderRow.id.desc())
            .limit(limit)
        )
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._order_from_rows(OrderID(row.id), row) for row in rows
        )

    def _order_from_rows(self, order_id: OrderID, row: OrderRow) -> Order:
        """Handles order from rows.

        :param order_id: id of the order.
        :param row: the row.

        :return: the Order result.
        """
        blocks_stmt = (
            select(OrderBlockRow)
            .where(OrderBlockRow.order_id == order_id.value)
            .order_by(OrderBlockRow.position)
        )
        block_rows = self._session.execute(blocks_stmt).scalars().all()
        pages: dict[PageSpecification, int] = {}
        productions: dict[PageSpecification, ProductionSetup] = {}
        for block_row in block_rows:
            specification, page_count, setup = load_page(
                self._session, block_row.part_id,
            )
            pages[specification] = page_count
            productions[specification] = setup

        works_stmt = (
            select(OrderAdditionalWorkRow)
            .where(OrderAdditionalWorkRow.order_id == order_id.value)
            .order_by(OrderAdditionalWorkRow.position)
        )
        work_rows = self._session.execute(works_stmt).scalars().all()
        operations = tuple(
            AdditionalWork(
                name=work_row.name,
                price=Money(work_row.price),
                description=work_row.description,
                markup=Percent(work_row.markup),
            )
            for work_row in work_rows
        )

        order = Order(
            id=order_id,
            product=Product(
                parts_markup=Percent(row.parts_markup),
                pages=pages,
                operations=operations,
            ),
            count=row.count,
            description=row.description,
            created_at=row.created_at,
        )
        return self._attach_print_runs(order, productions)

    def _production_for_page(
            self,
            order: Order,
            specification: PageSpecification,
    ) -> ProductionSetup:
        """Returns the production setup for one product page.

        :param order: the order.
        :param specification: the page specification.

        :raises InvalidInput: if no run matches the specification.
        """
        for run in order.print_runs:
            if run.specification == specification:
                return run.production
        raise InvalidInput(
            subject="order",
            reason="нет настройки производства для страницы",
        )

    def _attach_print_runs(
            self,
            order: Order,
            block_productions: dict[PageSpecification, ProductionSetup],
    ) -> Order:
        """Fills ``order.print_runs`` from storage or from product blocks.

        :param order: the order.
        :param block_productions: setups loaded from order blocks.

        :return: the same order with ``print_runs`` set.
        """
        stored = SqlPrintRunRepository(self._session).take_all_for_order(order.id)
        if stored:
            order.print_runs = list(stored)
        else:
            order.print_runs = [
                PrintRun(
                    id=PrintRunID(position),
                    page_needed=order.count * page_count,
                    specification=specification,
                    production=block_productions[specification],
                )
                for position, (specification, page_count) in enumerate(
                    order.product.pages.items(),
                )
            ]
        self._restore_print_run_id_counter(order)
        return order

    def _sync_print_run_id_counter(self, order: Order) -> None:
        """Writes the next print-run id for this order.

        :param order: the order.
        """
        row = self._session.get(PrintRunIdCounterRow, order.id.value)
        next_value = order._next_print_run_id  # pylint: disable=protected-access
        if row is None:
            self._session.add(
                PrintRunIdCounterRow(
                    order_id=order.id.value,
                    next_value=next_value,
                ),
            )
            return
        row.next_value = next_value

    def _restore_print_run_id_counter(self, order: Order) -> None:
        """Restores the next print-run id after loading the order.

        :param order: the order.
        """
        row = self._session.get(PrintRunIdCounterRow, order.id.value)
        if row is not None:
            order._next_print_run_id = row.next_value  # pylint: disable=protected-access
            return
        if order.print_runs:
            order._next_print_run_id = 1 + max(  # pylint: disable=protected-access
                run.id.value for run in order.print_runs
            )
            return
        order._next_print_run_id = 0  # pylint: disable=protected-access
