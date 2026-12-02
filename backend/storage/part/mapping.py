"""Maps stored page rows and operation subtypes to domain production."""

from __future__ import annotations

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.materials.film import FilmID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.product import Lamination, PageSpecification
from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.part.tables import (
    PartCutRow,
    PartDieCutRow,
    PartLaminateRow,
    PartOperationRow,
    PartPrintRow,
    PartRow,
)


__all__ = [
    "load_page",
    "persist_page",
]


def load_page(
        session: Session,
        page_id: int,
) -> tuple[PageSpecification, int, Sheet, dict[RunOperation, int]]:
    """Loads a page specification, count, sheet, and operation counts.

    Does not validate operations against the specification.

    :param session: database session.
    :param page_id: id of the stored page row.

    :raises LookupError: if ``page_id`` is not found.
    :raises InvalidInput: if the stored specification is invalid.
    :raises RuntimeError: if stored operation rows are inconsistent.

    :return: the specification, count, press sheet, and operations with times.
    """
    row = session.get(PartRow, page_id)
    if row is None:
        raise LookupError(f"page id={page_id}")

    sheet_id = SheetID(row.sheet_id)
    sheet = SqlSheetRepository(session).take(sheet_id)
    edges = SqlEdgesRepository(session).edges_from_row_id(row.edges_id)
    chroma = SqlChromaRepository(session).chroma_from_row_id(row.chroma_id)
    film_id = FilmID(row.film_id) if row.film_id is not None else None
    specification = PageSpecification(
        target=SqlFormatRepository(session).format_from_row_id(row.format_id),
        paper_type=PaperType(row.paper_type),
        paper_density=PaperDensity(row.paper_density),
        chroma=chroma,
        lamination=Lamination[row.lamination],
        film_id=film_id,
        die_cut=row.die_cut,
        edges=edges,
    )
    operations = _load_operations(session, page_id, sheet, film_id)
    return specification, row.count, sheet, operations


def persist_page(
        session: Session,
        specification: PageSpecification,
        count: int,
        sheet: Sheet,
        operations: Mapping[RunOperation, int],
) -> int:
    """Writes a page specification, count, sheet, and operations; returns the row id.

    :param session: database session.
    :param specification: the specification.
    :param count: how many of this page are in one product, or 0 for a run.
    :param sheet: press sheet for this part.
    :param operations: operation instances and persisted run counts.

    :return: the int result.
    """
    spec = specification
    edges_id = SqlEdgesRepository(session).find_or_add(spec.edges)
    chroma_id = SqlChromaRepository(session).find_or_add(spec.chroma)
    film_id = spec.film_id.value if spec.film_id is not None else None
    format_id = SqlFormatRepository(session).find_or_add(spec.target)
    row = PartRow(
        count=count,
        format_id=format_id,
        sheet_id=sheet.id.value,
        edges_id=edges_id,
        paper_type=spec.paper_type.value,
        paper_density=spec.paper_density.value,
        chroma_id=chroma_id,
        lamination=spec.lamination.name,
        film_id=film_id,
        die_cut=spec.die_cut,
    )
    session.add(row)
    session.flush()
    for position, (operation, times) in enumerate(operations.items()):
        kind = _operation_kind(operation)
        op_row = PartOperationRow(
            part_id=row.id,
            position=position,
            kind=kind,
            times=times,
        )
        session.add(op_row)
        session.flush()
        _persist_operation_subtype(session, op_row.id, operation)
    return row.id


def _load_operations(
        session: Session,
        part_id: int,
        sheet: Sheet,
        film_id: FilmID | None,
) -> dict[RunOperation, int]:
    """Loads operation value objects and persisted counts for one part.

    :param session: database session.
    :param part_id: id of the stored page row.
    :param sheet: the press sheet stored on the page.
    :param film_id: the film stored on the page, if the page is laminated.

    :return: operations in storage order with ``times``.
    """
    stmt = (
        select(PartOperationRow)
        .where(PartOperationRow.part_id == part_id)
        .order_by(PartOperationRow.position)
    )
    op_rows = session.execute(stmt).scalars().all()
    loaded: dict[RunOperation, int] = {}
    for op_row in op_rows:
        operation = _load_operation_subtype(session, op_row, sheet, film_id)
        loaded[operation] = op_row.times
    return loaded


def _require_subtype_row(
    row: object | None,
    table: str,
    operation_id: int,
) -> object:
    """Handles require subtype row.

    :param row: the row.
    :param table: the table.
    :param operation_id: id of the operation.

    :raises RuntimeError: when the operation fails.

    :return: the object result.
    """
    if row is None:
        raise RuntimeError(f"missing {table} for operation id={operation_id}")
    return row


def _load_operation_subtype(
    session: Session,
    op_row: PartOperationRow,
    sheet: Sheet,
    film_id: FilmID | None,
) -> RunOperation:
    """Handles load operation subtype.

    :param session: database session.
    :param op_row: the op row.
    :param sheet: the press sheet stored on the page.
    :param film_id: the film stored on the page, if the page is laminated.

    :raises RuntimeError: when the operation fails.

    :return: the RunOperation result.
    """
    if op_row.kind == "print":
        sub = _require_subtype_row(
            session.get(PartPrintRow, op_row.id),
            "part_prints",
            op_row.id,
        )
        return Print(
            printer_id=PrinterID(sub.printer_id),
            operator_id=PressOperatorID(sub.operator_id),
            sheet=sheet,
        )
    if op_row.kind == "laminate":
        sub = _require_subtype_row(
            session.get(PartLaminateRow, op_row.id),
            "part_laminates",
            op_row.id,
        )
        if film_id is None:
            raise RuntimeError(
                f"missing film for laminate operation id={op_row.id}",
            )
        return Laminate(
            laminator_id=LaminatorID(sub.laminator_id),
            operator_id=LaminatorOperatorID(sub.operator_id),
            film=film_id,
        )
    if op_row.kind == "cut":
        sub = _require_subtype_row(
            session.get(PartCutRow, op_row.id),
            "part_cuts",
            op_row.id,
        )
        return Cut(
            cutter_id=CutterID(sub.cutter_id),
            operator_id=CutterOperatorID(sub.operator_id),
        )
    if op_row.kind == "die_cut":
        sub = _require_subtype_row(
            session.get(PartDieCutRow, op_row.id),
            "part_die_cuts",
            op_row.id,
        )
        return DieCut(operator_id=DieCutterOperatorID(sub.operator_id))
    raise RuntimeError(f"unknown operation kind {op_row.kind!r}")


def _persist_operation_subtype(
    session: Session,
    operation_id: int,
    operation: RunOperation,
) -> None:
    """Handles persist operation subtype.

    :param session: database session.
    :param operation_id: id of the operation.
    :param operation: the operation.

    :raises RuntimeError: when the operation fails.
    """
    kind = _operation_kind(operation)
    if kind == "print":
        assert isinstance(operation, Print)
        session.add(
            PartPrintRow(
                operation_id=operation_id,
                printer_id=operation.printer_id.value,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    if kind == "laminate":
        assert isinstance(operation, Laminate)
        session.add(
            PartLaminateRow(
                operation_id=operation_id,
                laminator_id=operation.laminator_id.value,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    if kind == "cut":
        assert isinstance(operation, Cut)
        session.add(
            PartCutRow(
                operation_id=operation_id,
                cutter_id=operation.cutter_id.value,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    if kind == "die_cut":
        assert isinstance(operation, DieCut)
        session.add(
            PartDieCutRow(
                operation_id=operation_id,
                operator_id=operation.operator_id.value,
            ),
        )
        return
    raise RuntimeError(f"unknown operation kind {kind!r}")


def _operation_kind(operation: RunOperation) -> str:
    """Handles operation kind.

    :param operation: the operation.

    :raises RuntimeError: when the operation fails.

    :return: the str result.
    """
    if isinstance(operation, Print):
        return "print"
    if isinstance(operation, Laminate):
        return "laminate"
    if isinstance(operation, Cut):
        return "cut"
    if isinstance(operation, DieCut):
        return "die_cut"
    raise RuntimeError(f"unsupported operation type {type(operation)!r}")