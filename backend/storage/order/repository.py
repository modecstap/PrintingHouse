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
from backend.new_core.materials.sheet import Sheet
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.order.order import Order, OrderID
from backend.new_core.imposition import Imposition
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.product import (
    AdditionalWork,
    Binding,
    BindingSide,
    BindingType,
    GlueBinding,
    HardcoverBinding,
    PageSpecification,
    Product,
    SpiralBinding,
    StapleBinding,
)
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
        try:
            self._session.add(
                OrderRow(
                    id=order.id.value,
                    count=order.count,
                    parts_markup=order.product.parts_markup.value,
                    binding_markup=order.product.binding_markup.value,
                    description=order.description,
                    created_at=order.created_at,
                    **_binding_row_fields(order.product.binding),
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
            order.id,
            list(zip(order.product.pages, order.print_runs, strict=True)),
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
        row.binding_markup = order.product.binding_markup.value
        row.description = order.description
        _apply_binding_fields(row, order.product.binding)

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
            order.id,
            list(zip(order.product.pages, order.print_runs, strict=True)),
        )
        self._sync_print_run_id_counter(order)

    def delete(self, order_id: OrderID) -> None:
        """Removes the order with this id.

        :param order_id:

        :raises OrderNotFound: if there is no order.
        """
        row = self._session.get(OrderRow, order_id.value)
        if row is None:
            raise OrderNotFound("delete", order_id)

        part_ids = self._session.execute(
            select(OrderBlockRow.part_id).where(
                OrderBlockRow.order_id == order_id.value,
            ),
        ).scalars().all()

        self._session.delete(row)
        for part_id in part_ids:
            self._session.execute(delete(PartRow).where(PartRow.id == part_id))
        self._session.flush()

    def _save_pages(self, order: Order) -> None:
        """Writes one page row for each page specification.

        :param order: the order.
        """
        for position, ((spec, page_count), run) in enumerate(
            zip(
                order.product.pages.items(),
                order.print_runs,
                strict=True,
            ),
        ):
            part_id = persist_page(
                self._session,
                spec,
                page_count,
                run.imposition.press_sheet,
                run.operations,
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
        block_operations: list[
            tuple[PageSpecification, Sheet, dict[RunOperation, int]]
        ] = []
        for block_row in block_rows:
            specification, page_count, sheet, operations = load_page(
                self._session, block_row.part_id,
            )
            pages[specification] = page_count
            block_operations.append((specification, sheet, operations))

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

        binding = _binding_from_row(row)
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
        return self._attach_print_runs(order, block_operations)

    def _attach_print_runs(
            self,
            order: Order,
            block_operations: list[
                tuple[PageSpecification, Sheet, dict[RunOperation, int]],
            ],
    ) -> Order:
        """Fills ``order.print_runs`` from storage or from product blocks.

        :param order: the order.
        :param block_operations: specs, sheets, and operations per block row.

        :return: the same order with ``print_runs`` set.
        """
        if len(block_operations) != len(order.product.pages):
            raise InvalidInput(
                subject="order",
                reason="нет настройки производства для страницы",
            )
        press_spreads = {
            spec: order.product.press_spread(spec)
            for spec in order.product.pages
        }
        stored = SqlPrintRunRepository(self._session).take_all_for_order(
            order.id, press_spreads,
        )
        if stored:
            order.adopt_print_runs(stored)
        else:
            runs: list[PrintRun] = []
            for position, (specification, sheet, operations) in enumerate(
                block_operations,
            ):
                spread = press_spreads[specification]
                imposition = Imposition(
                    spread=spread,
                    press_sheet=sheet,
                    edges=specification.edges,
                )
                page_needed = order.count * order.product.printed_pieces(
                    specification,
                )
                run = PrintRun(
                    PrintRunID(position),
                    imposition,
                    page_needed,
                )
                for operation, times in operations.items():
                    chroma = (
                        specification.chroma
                        if isinstance(operation, Print)
                        else None
                    )
                    lamination = (
                        specification.lamination
                        if isinstance(operation, Laminate)
                        else None
                    )
                    run.restore(
                        operation,
                        times,
                        chroma=chroma,
                        lamination=lamination,
                    )
                runs.append(run)
            order.adopt_print_runs(runs)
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


def _binding_type_name(binding: Binding) -> str:
    """Returns the persisted binding type name for a domain binding.

    :param binding: the product binding.

    :return: ``STAPLE``, ``GLUE``, ``SPIRAL``, or ``HARDCOVER``.
    """
    return type(binding).type.name


def _null_binding_fields() -> dict[str, object]:
    """All-null binding column values."""
    return {
        "binding_type": None,
        "binding_side": None,
        "binding_salary": None,
        "binding_spring_id": None,
        "binding_staple_id": None,
        "binding_staple_operator_id": None,
        "binding_staple_binder_id": None,
        "binding_staple_count": None,
        "binding_glue_id": None,
        "binding_glue_operator_id": None,
        "binding_glue_binder_id": None,
        "binding_spiral_operator_id": None,
        "binding_spiral_binder_id": None,
    }


def _binding_row_fields(binding: Binding | None) -> dict[str, object]:
    """Column values for one optional product binding on the order row.

    :param binding: the product binding, if any.

    :return: keys for ``OrderRow`` constructor or ``_apply_binding_fields``.
    """
    if binding is None:
        return _null_binding_fields()
    fields = _null_binding_fields()
    fields["binding_type"] = _binding_type_name(binding)
    fields["binding_side"] = binding.side.name
    if isinstance(binding, StapleBinding):
        fields["binding_staple_id"] = binding.staple_id.value
        fields["binding_staple_operator_id"] = binding.operator_id.value
        fields["binding_staple_binder_id"] = binding.binder_id.value
        fields["binding_staple_count"] = binding.staple_count
    elif isinstance(binding, GlueBinding):
        fields["binding_glue_id"] = binding.glue_id.value
        fields["binding_glue_operator_id"] = binding.operator_id.value
        fields["binding_glue_binder_id"] = binding.binder_id.value
    elif isinstance(binding, SpiralBinding):
        fields["binding_spring_id"] = binding.spring_id.value
        fields["binding_spiral_operator_id"] = binding.operator_id.value
        fields["binding_spiral_binder_id"] = binding.binder_id.value
    elif isinstance(binding, HardcoverBinding):
        fields["binding_salary"] = binding.salary.amount
    return fields


def _apply_binding_fields(row: OrderRow, binding: Binding | None) -> None:
    """Writes binding columns on an existing order row.

    :param row: the order row.
    :param binding: the product binding, if any.
    """
    for key, value in _binding_row_fields(binding).items():
        setattr(row, key, value)


def _binding_from_row(row: OrderRow) -> Binding | None:
    """Builds a domain binding from stored order columns.

    :param row: the order row.

    :raises InvalidInput: if binding columns do not match the stored type.

    :return: the binding, or ``None`` when the order has no binding.
    """
    if row.binding_type is None:
        return None
    if row.binding_side is None:
        raise InvalidInput(
            subject="order",
            reason=f"binding_type={row.binding_type}: нет binding_side",
        )
    binding_type = BindingType[row.binding_type]
    side = BindingSide[row.binding_side]
    if binding_type is BindingType.STAPLE:
        for col in (
            row.binding_staple_id,
            row.binding_staple_operator_id,
            row.binding_staple_binder_id,
            row.binding_staple_count,
        ):
            if col is None:
                raise InvalidInput(
                    subject="order",
                    reason=f"binding_type=STAPLE: неполные поля переплёта",
                )
        return StapleBinding(
            side=side,
            staple_id=StapleID(row.binding_staple_id),
            operator_id=StapleOperatorID(row.binding_staple_operator_id),
            binder_id=StapleBinderID(row.binding_staple_binder_id),
            staple_count=row.binding_staple_count,
        )
    if binding_type is BindingType.GLUE:
        for col in (
            row.binding_glue_id,
            row.binding_glue_operator_id,
            row.binding_glue_binder_id,
        ):
            if col is None:
                raise InvalidInput(
                    subject="order",
                    reason="binding_type=GLUE: неполные поля переплёта",
                )
        return GlueBinding(
            side=side,
            glue_id=GlueID(row.binding_glue_id),
            operator_id=GlueOperatorID(row.binding_glue_operator_id),
            binder_id=GlueBinderID(row.binding_glue_binder_id),
        )
    if binding_type is BindingType.SPIRAL:
        for col in (
            row.binding_spring_id,
            row.binding_spiral_operator_id,
            row.binding_spiral_binder_id,
        ):
            if col is None:
                raise InvalidInput(
                    subject="order",
                    reason="binding_type=SPIRAL: неполные поля переплёта",
                )
        return SpiralBinding(
            side=side,
            spring_id=SpringID(row.binding_spring_id),
            operator_id=SpiralOperatorID(row.binding_spiral_operator_id),
            binder_id=SpiralBinderID(row.binding_spiral_binder_id),
        )
    if binding_type is BindingType.HARDCOVER:
        if row.binding_salary is None:
            raise InvalidInput(
                subject="order",
                reason="binding_type=HARDCOVER: нет binding_salary",
            )
        return HardcoverBinding(
            side=side,
            salary=Money(row.binding_salary),
        )
    raise InvalidInput(
        subject="order",
        reason=f"неизвестный тип переплёта: {row.binding_type}",
    )
