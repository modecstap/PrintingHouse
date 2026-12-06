"""Save and load print runs for one order."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.new_core.imposition import Imposition
from backend.new_core.imposition.spread import Spread
from backend.new_core.materials.film import FilmID
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.product import Lamination, PageSpecification
from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.sheet import SheetID
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.order.print_run.tables import (
    PrintRunCutRow,
    PrintRunDieCutRow,
    PrintRunLaminateRow,
    PrintRunOperationRow,
    PrintRunPrintRow,
    PrintRunRow,
)


__all__ = [
    "delete_print_runs_for_order",
    "load_print_runs_for_order",
    "save_print_runs_for_order",
]


def delete_print_runs_for_order(session: Session, order_id: int) -> None:
    """Removes every print run row for the order.

    :param session: database session.
    :param order_id: stored order id.
    """
    session.execute(
        delete(PrintRunRow).where(PrintRunRow.order_id == order_id),
    )


def save_print_runs_for_order(
        session: Session,
        order_id: OrderID,
        print_runs: Sequence[PrintRun],
) -> None:
    """Replaces all print runs for the order.

    :param session: database session.
    :param order_id: stored order id.
    :param print_runs: runs in list order; ``position`` matches enumeration.
    """
    delete_print_runs_for_order(session, order_id.value)
    edges_repo = SqlEdgesRepository(session)
    chroma_repo = SqlChromaRepository(session)
    for position, run in enumerate(print_runs):
        chroma_id = (
            chroma_repo.find_or_add(run.chroma)
            if run.chroma is not None
            else None
        )
        lamination = (
            run.lamination.name if run.lamination is not None else None
        )
        run_row = PrintRunRow(
            order_id=order_id.value,
            id=run.id.value,
            position=position,
            page_needed=run.page_needed,
            press_sheet_id=run.imposition.press_sheet.id.value,
            edges_id=edges_repo.find_or_add(run.imposition.edges),
            chroma_id=chroma_id,
            lamination=lamination,
        )
        session.add(run_row)
        session.flush()
        for op_position, (operation, times) in enumerate(run.operations.items()):
            kind = _operation_kind(operation)
            op_row = PrintRunOperationRow(
                order_id=order_id.value,
                print_run_id=run.id.value,
                position=op_position,
                kind=kind,
                times=times,
            )
            session.add(op_row)
            session.flush()
            _persist_operation_subtype(session, op_row.id, operation)


def load_print_runs_for_order(
        session: Session,
        order_id: OrderID,
        page_specs_by_position: Sequence[PageSpecification],
        press_spreads: Mapping[PageSpecification, Spread],
) -> tuple[PrintRun, ...]:
    """Loads print runs from storage.

    :param session: database session.
    :param order_id: stored order id.
    :param page_specs_by_position: page at each stored ``position``.
    :param press_spreads: imposition spread per page specification.

    :raises RuntimeError: if a run position has no matching product page.

    :return: runs ordered by ``position``.
    """
    stmt = (
        select(PrintRunRow)
        .where(PrintRunRow.order_id == order_id.value)
        .order_by(PrintRunRow.position)
    )
    rows = session.execute(stmt).scalars().all()
    if not rows:
        return ()
    sheet_repo = SqlSheetRepository(session)
    edges_repo = SqlEdgesRepository(session)
    chroma_repo = SqlChromaRepository(session)
    runs: list[PrintRun] = []
    for row in rows:
        if row.position >= len(page_specs_by_position):
            raise RuntimeError(
                f"print run order_id={order_id.value} id={row.id}: "
                f"position={row.position} has no product page",
            )
        page_spec = page_specs_by_position[row.position]
        spread = press_spreads.get(page_spec)
        if spread is None:
            raise RuntimeError(
                f"print run id={row.id}: no press spread for specification",
            )
        press_sheet = sheet_repo.take(SheetID(row.press_sheet_id))
        edges = edges_repo.edges_from_row_id(row.edges_id)
        imposition = Imposition(
            spread=spread,
            press_sheet=press_sheet,
            edges=edges,
        )
        run = PrintRun(
            PrintRunID(row.id),
            imposition,
            row.page_needed,
            page_target=page_spec.target,
        )
        chroma = (
            chroma_repo.chroma_from_row_id(row.chroma_id)
            if row.chroma_id is not None
            else None
        )
        lamination = (
            Lamination[row.lamination]
            if row.lamination is not None
            else None
        )
        for operation, times in _load_operations(session, row):
            if isinstance(operation, Print):
                if chroma is None:
                    raise RuntimeError(
                        f"print run id={row.id}: missing chroma for print",
                    )
                run.restore(operation, times, chroma=chroma)
            elif isinstance(operation, Laminate):
                if lamination is None:
                    raise RuntimeError(
                        f"print run id={row.id}: missing lamination",
                    )
                run.restore(operation, times, lamination=lamination)
            else:
                run.restore(operation, times)
        runs.append(run)
    return tuple(runs)


def _load_operations(
        session: Session,
        run_row: PrintRunRow,
) -> list[tuple[RunOperation, int]]:
    """Loads operation value objects for one print run.

    :param session: database session.
    :param run_row: the stored print run row.

    :return: operations in storage order with ``times``.
    """
    stmt = (
        select(PrintRunOperationRow)
        .where(
            PrintRunOperationRow.order_id == run_row.order_id,
            PrintRunOperationRow.print_run_id == run_row.id,
        )
        .order_by(PrintRunOperationRow.position)
    )
    op_rows = session.execute(stmt).scalars().all()
    loaded: list[tuple[RunOperation, int]] = []
    sheet_repo = SqlSheetRepository(session)
    for op_row in op_rows:
        operation = _load_operation_subtype(session, op_row, sheet_repo)
        loaded.append((operation, op_row.times))
    return loaded


def _require_subtype_row(
    row: object | None,
    table: str,
    operation_id: int,
) -> object:
    if row is None:
        raise RuntimeError(f"missing {table} for operation id={operation_id}")
    return row


def _load_operation_subtype(
    session: Session,
    op_row: PrintRunOperationRow,
    sheet_repo: SqlSheetRepository,
) -> RunOperation:
    if op_row.kind == "print":
        sub = _require_subtype_row(
            session.get(PrintRunPrintRow, op_row.id),
            "print_run_prints",
            op_row.id,
        )
        sheet = sheet_repo.take(SheetID(sub.sheet_id))
        return Print(
            printer_id=PrinterID(sub.printer_id),
            operator_id=PressOperatorID(sub.operator_id),
            sheet=sheet,
        )
    if op_row.kind == "laminate":
        sub = _require_subtype_row(
            session.get(PrintRunLaminateRow, op_row.id),
            "print_run_laminates",
            op_row.id,
        )
        return Laminate(
            laminator_id=LaminatorID(sub.laminator_id),
            operator_id=LaminatorOperatorID(sub.operator_id),
            film=FilmID(sub.film_id),
        )
    if op_row.kind == "cut":
        sub = _require_subtype_row(
            session.get(PrintRunCutRow, op_row.id),
            "print_run_cuts",
            op_row.id,
        )
        return Cut(
            cutter_id=CutterID(sub.cutter_id),
            operator_id=CutterOperatorID(sub.operator_id),
        )
    if op_row.kind == "die_cut":
        sub = _require_subtype_row(
            session.get(PrintRunDieCutRow, op_row.id),
            "print_run_die_cuts",
            op_row.id,
        )
        return DieCut(operator_id=DieCutterOperatorID(sub.operator_id))
    raise RuntimeError(f"unknown operation kind {op_row.kind!r}")


def _persist_operation_subtype(
    session: Session,
    operation_id: int,
    operation: RunOperation,
) -> None:
    kind = _operation_kind(operation)
    if kind == "print":
        assert isinstance(operation, Print)
        session.add(
            PrintRunPrintRow(
                operation_id=operation_id,
                printer_id=operation.printer_id.value,
                operator_id=operation.operator_id.value,
                sheet_id=operation.sheet.id.value,
            ),
        )
        return
    if kind == "laminate":
        assert isinstance(operation, Laminate)
        session.add(
            PrintRunLaminateRow(
                operation_id=operation_id,
                laminator_id=operation.laminator_id.value,
                operator_id=operation.operator_id.value,
                film_id=operation.film.value,
            ),
        )
        return
    if kind == "cut":
        assert isinstance(operation, Cut)
        session.add(
            PrintRunCutRow(
                operation_id=operation_id,
                cutter_id=operation.cutter_id.value,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    if kind == "die_cut":
        assert isinstance(operation, DieCut)
        session.add(
            PrintRunDieCutRow(
                operation_id=operation_id,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    raise RuntimeError(f"unknown operation kind {kind!r}")


def _operation_kind(operation: RunOperation) -> str:
    if isinstance(operation, Print):
        return "print"
    if isinstance(operation, Laminate):
        return "laminate"
    if isinstance(operation, Cut):
        return "cut"
    if isinstance(operation, DieCut):
        return "die_cut"
    raise RuntimeError(f"unsupported operation type {type(operation)!r}")