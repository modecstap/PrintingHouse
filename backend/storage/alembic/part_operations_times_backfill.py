"""Backfill ``part_operations.times`` before the column becomes NOT NULL."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.equipment.cutter import CutterNotFound
from backend.new_core.errors import InvalidInput
from backend.new_core.imposition import Imposition
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.product import PageSpecification, Product
from backend.new_core.values.percent import Percent
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.order.repository import _binding_from_row
from backend.storage.order.tables import OrderBlockRow, OrderRow
from backend.storage.part.mapping import load_page
from backend.storage.part.tables import PartOperationRow, PartRow
from backend.storage.print_run.tables import PrintRunRow

__all__ = ["backfill_part_operation_times"]


def backfill_part_operation_times(session: Session) -> None:
    """Computes and writes ``times`` for every stored part operation row.

    :param session: Alembic-bound session.
    """
    _reject_inconsistent_parts(session)
    run_part_times: dict[int, dict[int, int]] = {}
    run_rows = session.execute(
        select(PrintRunRow).order_by(PrintRunRow.order_id, PrintRunRow.position),
    ).scalars().all()
    for row in run_rows:
        run_part_times[row.part_id] = _times_for_part(
            session,
            row.order_id,
            row.part_id,
            row.required_count,
        )
    for part_id, times_by_op in run_part_times.items():
        _write_times(session, part_id, times_by_op)

    block_rows = session.execute(
        select(OrderBlockRow).order_by(
            OrderBlockRow.order_id,
            OrderBlockRow.position,
        ),
    ).scalars().all()
    for block in block_rows:
        run_row = session.execute(
            select(PrintRunRow).where(
                PrintRunRow.order_id == block.order_id,
                PrintRunRow.position == block.position,
            ),
        ).scalar_one_or_none()
        if run_row is not None:
            source = run_part_times.get(run_row.part_id)
            if source is None:
                raise RuntimeError(
                    f"part id={block.part_id}: нет times у print-run part "
                    f"id={run_row.part_id}",
                )
            _copy_times_between_parts(
                session,
                run_row.part_id,
                block.part_id,
            )
            continue
        order_row = session.get(OrderRow, block.order_id)
        if order_row is None:
            raise RuntimeError(
                f"order id={block.order_id} missing for block part "
                f"id={block.part_id}",
            )
        part_row = session.get(PartRow, block.part_id)
        if part_row is None:
            raise RuntimeError(f"part id={block.part_id} missing")
        page_needed = order_row.count * part_row.count
        times_by_op = _times_for_part(
            session,
            block.order_id,
            block.part_id,
            page_needed,
        )
        _write_times(session, block.part_id, times_by_op)


def _reject_inconsistent_parts(session: Session) -> None:
    """Stops the upgrade when a part has invalid operation counts.

    :param session: the session.

    :raises RuntimeError: when a part cannot be backfilled.
    """
    from sqlalchemy import func

    grouped = session.execute(
        select(
            PartRow.id,
            func.count()
            .filter(PartOperationRow.kind == "print")
            .label("prints"),
            func.count()
            .filter(PartOperationRow.kind == "laminate")
            .label("laminates"),
            func.count()
            .filter(PartOperationRow.kind == "cut")
            .label("cuts"),
            func.count()
            .filter(PartOperationRow.kind == "die_cut")
            .label("die_cuts"),
        )
        .select_from(PartRow)
        .outerjoin(
            PartOperationRow,
            PartOperationRow.part_id == PartRow.id,
        )
        .group_by(PartRow.id),
    )
    for part_id, prints, laminates, cuts, die_cuts in grouped:
        reasons: list[str] = []
        if prints > 1:
            reasons.append(f"печатей больше одной, печатей={prints}")
        if laminates > 1:
            reasons.append(f"ламинаций больше одной, ламинаций={laminates}")
        if cuts > 1:
            reasons.append(f"резок больше одной, резок={cuts}")
        if die_cuts > 1:
            reasons.append(f"высечек больше одной, высечек={die_cuts}")
        if reasons:
            raise RuntimeError(f"part id={part_id}: {'; '.join(reasons)}")


def _times_for_part(
    session: Session,
    order_id: int,
    part_id: int,
    page_needed: int,
) -> dict[int, int]:
    """Returns operation-row id to ``times`` for one stored part.

    :param session: the session.
    :param order_id: parent order.
    :param part_id: stored part row.
    :param page_needed: domain ``PrintRun.page_needed``.

    :raises RuntimeError: when assembly or pricing prep fails.
    """
    specification, _, sheet, stored_ops = load_page(session, part_id)
    product = _product_for_order(session, order_id)
    operations = _page_operations_from_dict(stored_ops, sheet)
    spread = product.press_spread(specification)
    try:
        imposition = Imposition(
            spread=spread,
            press_sheet=operations.press_sheet,
            edges=specification.edges,
        )
        run = PrintRun(PrintRunID(0), imposition, page_needed)
        _fill_run_from_page_operations(
            session,
            run,
            operations,
            specification,
            part_id,
        )
    except InvalidInput as exc:
        raise RuntimeError(f"part id={part_id}: {exc}") from exc

    loaded_ops = tuple(stored_ops.keys())
    op_rows = session.execute(
        select(PartOperationRow)
        .where(PartOperationRow.part_id == part_id)
        .order_by(PartOperationRow.position),
    ).scalars().all()
    if len(op_rows) != len(loaded_ops):
        raise RuntimeError(
            f"part id={part_id}: operations count mismatch",
        )
    times_by_op: dict[int, int] = {}
    for op_row, operation in zip(op_rows, loaded_ops, strict=True):
        if operation not in run.operations:
            raise RuntimeError(
                f"part id={part_id}: operation id={op_row.id} "
                f"kind={op_row.kind!r} has no computed times",
            )
        times_by_op[op_row.id] = run.operations[operation]
    return times_by_op


def _copy_times_between_parts(
    session: Session,
    source_part_id: int,
    target_part_id: int,
) -> None:
    """Copies backfilled ``times`` from one part to another by position.

    :param session: the session.
    :param source_part_id: part that was backfilled first.
    :param target_part_id: sibling part at the same order position.
    """
    source_rows = session.execute(
        select(PartOperationRow)
        .where(PartOperationRow.part_id == source_part_id)
        .order_by(PartOperationRow.position),
    ).scalars().all()
    target_rows = session.execute(
        select(PartOperationRow)
        .where(PartOperationRow.part_id == target_part_id)
        .order_by(PartOperationRow.position),
    ).scalars().all()
    if len(source_rows) != len(target_rows):
        raise RuntimeError(
            f"part id={target_part_id}: operations count mismatch "
            f"with source part id={source_part_id}",
        )
    for source, target in zip(source_rows, target_rows, strict=True):
        if source.kind != target.kind:
            raise RuntimeError(
                f"part id={target_part_id}: kind {target.kind!r} != "
                f"{source.kind!r} on source part id={source_part_id}",
            )
        if source.times is None:
            raise RuntimeError(
                f"part id={source_part_id}: operation id={source.id} "
                "has no times",
            )
        target.times = source.times


def _write_times(
    session: Session,
    part_id: int,
    times_by_op: dict[int, int],
) -> None:
    """Updates ``times`` on each operation row for ``part_id``.

    :param session: the session.
    :param part_id: stored part row.
    :param times_by_op: operation id to count.
    """
    op_rows = session.execute(
        select(PartOperationRow).where(PartOperationRow.part_id == part_id),
    ).scalars().all()
    for op_row in op_rows:
        times = times_by_op.get(op_row.id)
        if times is None:
            raise RuntimeError(
                f"part id={part_id}: missing times for operation id={op_row.id}",
            )
        op_row.times = times


def _product_for_order(session: Session, order_id: int) -> Product:
    """Rebuilds the product graph for one order (pages only, no runs).

    :param session: the session.
    :param order_id: stored order.

    :raises RuntimeError: when the order row is missing.
    """
    order_row = session.get(OrderRow, order_id)
    if order_row is None:
        raise RuntimeError(f"order id={order_id} missing")
    block_rows = session.execute(
        select(OrderBlockRow)
        .where(OrderBlockRow.order_id == order_id)
        .order_by(OrderBlockRow.position),
    ).scalars().all()
    pages: dict = {}
    for block_row in block_rows:
        specification, page_count, _sheet, _ops = load_page(
            session,
            block_row.part_id,
        )
        pages[specification] = page_count
    return Product(
        parts_markup=Percent(order_row.parts_markup),
        binding_markup=Percent(order_row.binding_markup),
        pages=pages,
        operations=(),
        binding=_binding_from_row(order_row),
    )


def _page_operations_from_dict(
    operations: dict[RunOperation, int],
    sheet: Sheet,
) -> PageOperations:
    """Maps stored operations to page operations for assembly.

    :param operations: operations with persisted counts.
    :param sheet: press sheet from the part row.
    """
    print_op: Print | None = None
    laminate: Laminate | None = None
    die_cut: DieCut | None = None
    cut: Cut | None = None
    for operation in operations:
        if isinstance(operation, Print):
            print_op = operation
        elif isinstance(operation, Laminate):
            laminate = operation
        elif isinstance(operation, DieCut):
            die_cut = operation
        elif isinstance(operation, Cut):
            cut = operation
    return PageOperations(
        press_sheet=sheet,
        print=print_op,
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )


def _fill_run_from_page_operations(
    session: Session,
    run: PrintRun,
    operations: PageOperations,
    specification: PageSpecification,
    part_id: int,
) -> None:
    """Applies the same methods as ``assemble_print_runs`` for one run.

    :param session: the session.
    :param run: run under construction.
    :param operations: equipment for the page.
    :param specification: page specification.
    """
    if operations.print is not None:
        run.print(operations.print, specification.chroma)
    if operations.laminate is not None:
        run.laminate(operations.laminate, specification.lamination)
    if operations.die_cut is not None:
        run.die_cut(operations.die_cut)
    if operations.cut is not None:
        try:
            cutter = SqlCutterRepository(session).take(
                operations.cut.cutter_id,
            )
        except CutterNotFound as exc:
            raise RuntimeError(f"part id={part_id}: {exc}") from exc
        run.cut(operations.cut, cutter.max_stack)