"""SQL implementation of ``OrderRepository``."""

from __future__ import annotations

from sqlalchemy import delete, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.glue import GlueID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.product import (
    AdditionalWork,
    Binding,
    BindingSide,
    GlueBinding,
    HardcoverBinding,
    Product,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.storage.order.page_mapping import load_order_pages, persist_order_page
from backend.storage.order.print_run.mapping import (
    delete_print_runs_for_order,
    load_print_runs_for_order,
    save_print_runs_for_order,
)
from backend.storage.order.tables import (
    OrderAdditionalWorkRow,
    OrderGlueBindingRow,
    OrderHardcoverBindingRow,
    OrderPageRow,
    OrderRow,
    OrderSpiralBindingRow,
    OrderStapleBindingRow,
)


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

    def next_id(self) -> OrderID:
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
        next_print_run_id = order._next_print_run_id  # pylint: disable=protected-access
        try:
            self._session.add(
                OrderRow(
                    id=order.id.value,
                    count=order.count,
                    parts_markup=order.product.parts_markup.value,
                    binding_markup=order.product.binding_markup.value,
                    description=order.description,
                    created_at=order.created_at,
                    next_print_run_id=next_print_run_id,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            self._session.rollback()
            raise OrderIdOccupied("save", order.id) from exc

        self._write_additional_works(order)
        self._write_pages(order)
        self._write_binding(order)
        save_print_runs_for_order(
            self._session,
            order.id,
            order.print_runs,
        )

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
        row.binding_markup = order.product.binding_markup.value
        row.description = order.description
        row.next_print_run_id = order._next_print_run_id  # pylint: disable=protected-access

        self._delete_children(order.id.value)
        self._write_additional_works(order)
        self._write_pages(order)
        self._write_binding(order)
        save_print_runs_for_order(
            self._session,
            order.id,
            order.print_runs,
        )

    def delete(self, order_id: OrderID) -> None:
        """Removes the order with this id.

        :param order_id:

        :raises OrderNotFound: if there is no order.
        """
        row = self._session.get(OrderRow, order_id.value)
        if row is None:
            raise OrderNotFound("delete", order_id)
        self._session.delete(row)
        self._session.flush()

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

    def _delete_children(self, order_id: int) -> None:
        """Removes child rows before a replace re-insert.

        :param order_id: stored order id.
        """
        self._session.execute(
            delete(OrderAdditionalWorkRow).where(
                OrderAdditionalWorkRow.order_id == order_id,
            ),
        )
        self._session.execute(
            delete(OrderPageRow).where(OrderPageRow.order_id == order_id),
        )
        _delete_binding_rows(self._session, order_id)
        delete_print_runs_for_order(self._session, order_id)

    def _write_additional_works(self, order: Order) -> None:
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

    def _write_pages(self, order: Order) -> None:
        for position, (spec, page_count) in enumerate(
            order.product.pages.items(),
        ):
            persist_order_page(
                self._session,
                order.id.value,
                position,
                spec,
                page_count,
            )

    def _write_binding(self, order: Order) -> None:
        binding = order.product.binding
        if binding is None:
            return
        if isinstance(binding, StapleBinding):
            self._session.add(
                OrderStapleBindingRow(
                    order_id=order.id.value,
                    side=binding.side.name,
                    staple_id=binding.staple_id.value,
                    operator_id=binding.operator_id.value,
                    binder_id=binding.binder_id.value,
                    staple_count=binding.staple_count,
                ),
            )
            return
        if isinstance(binding, GlueBinding):
            self._session.add(
                OrderGlueBindingRow(
                    order_id=order.id.value,
                    side=binding.side.name,
                    glue_id=binding.glue_id.value,
                    operator_id=binding.operator_id.value,
                    binder_id=binding.binder_id.value,
                ),
            )
            return
        if isinstance(binding, SpiralBinding):
            self._session.add(
                OrderSpiralBindingRow(
                    order_id=order.id.value,
                    side=binding.side.name,
                    spring_id=binding.spring_id.value,
                    operator_id=binding.operator_id.value,
                    binder_id=binding.binder_id.value,
                    spring_count=binding.spring_count,
                ),
            )
            return
        if isinstance(binding, HardcoverBinding):
            self._session.add(
                OrderHardcoverBindingRow(
                    order_id=order.id.value,
                    side=binding.side.name,
                    salary=binding.salary.amount,
                ),
            )
            return
        raise InvalidInput(
            subject="order",
            reason=f"неизвестный тип переплёта: {type(binding).__name__}",
        )

    def _order_from_rows(self, order_id: OrderID, row: OrderRow) -> Order:
        """Handles order from rows.

        :param order_id: id of the order.
        :param row: the order row.

        :return: the Order result.
        """
        pages, specs_by_position = load_order_pages(
            self._session,
            order_id.value,
        )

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

        binding = _binding_from_tables(self._session, order_id.value)
        order = Order(
            id=order_id,
            product=Product(
                parts_markup=Percent(row.parts_markup),
                binding_markup=Percent(row.binding_markup),
                pages=pages,
                operations=operations,
                binding=binding,
            ),
            count=row.count,
            description=row.description,
            created_at=row.created_at,
        )
        press_spreads = {
            spec: order.product.press_spread(spec)
            for spec in order.product.pages
        }
        print_runs = load_print_runs_for_order(
            self._session,
            order_id,
            specs_by_position,
            press_spreads,
        )
        order.adopt_print_runs(print_runs)
        order._next_print_run_id = row.next_print_run_id  # pylint: disable=protected-access
        return order


def _delete_binding_rows(session: Session, order_id: int) -> None:
    session.execute(
        delete(OrderStapleBindingRow).where(
            OrderStapleBindingRow.order_id == order_id,
        ),
    )
    session.execute(
        delete(OrderGlueBindingRow).where(
            OrderGlueBindingRow.order_id == order_id,
        ),
    )
    session.execute(
        delete(OrderSpiralBindingRow).where(
            OrderSpiralBindingRow.order_id == order_id,
        ),
    )
    session.execute(
        delete(OrderHardcoverBindingRow).where(
            OrderHardcoverBindingRow.order_id == order_id,
        ),
    )


def _binding_from_tables(session: Session, order_id: int) -> Binding | None:
    staple = session.get(OrderStapleBindingRow, order_id)
    if staple is not None:
        return StapleBinding(
            side=BindingSide[staple.side],
            staple_id=StapleID(staple.staple_id),
            operator_id=StapleOperatorID(staple.operator_id),
            binder_id=StapleBinderID(staple.binder_id),
            staple_count=staple.staple_count,
        )
    glue = session.get(OrderGlueBindingRow, order_id)
    if glue is not None:
        return GlueBinding(
            side=BindingSide[glue.side],
            glue_id=GlueID(glue.glue_id),
            operator_id=GlueOperatorID(glue.operator_id),
            binder_id=GlueBinderID(glue.binder_id),
        )
    spiral = session.get(OrderSpiralBindingRow, order_id)
    if spiral is not None:
        return SpiralBinding(
            side=BindingSide[spiral.side],
            spring_id=SpringID(spiral.spring_id),
            operator_id=SpiralOperatorID(spiral.operator_id),
            binder_id=SpiralBinderID(spiral.binder_id),
            spring_count=spiral.spring_count,
        )
    hardcover = session.get(OrderHardcoverBindingRow, order_id)
    if hardcover is not None:
        return HardcoverBinding(
            side=BindingSide[hardcover.side],
            salary=Money(hardcover.salary),
        )
    return None