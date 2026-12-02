"""SQL helper that stores print-run rows for an order."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.new_core.imposition import Imposition
from backend.new_core.imposition.spread import Spread
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.order.order import OrderID
from backend.new_core.product import PageSpecification
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.storage.part.mapping import load_page, persist_page
from backend.storage.part.tables import PartRow
from backend.storage.print_run.tables import PrintRunRow


__all__ = ["SqlPrintRunRepository"]

class SqlPrintRunRepository:
    """Persists print runs per order in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take_all_for_order(
        self,
        order_id: OrderID,
        press_spreads: Mapping[PageSpecification, Spread] | None = None,
    ) -> tuple[PrintRun, ...]:
        """Returns every print run linked to the order.

        :param order_id: id of the order.
        :param press_spreads: imposition spread per block when reloading runs.

        :return: the tuple[PrintRun, ...] result.
        """
        stmt = (
            select(PrintRunRow)
            .where(PrintRunRow.order_id == order_id.value)
            .order_by(PrintRunRow.position)
        )
        rows = self._session.execute(stmt).scalars().all()
        runs: list[PrintRun] = []
        for row in rows:
            specification, _, sheet, operations = load_page(
                self._session, row.part_id,
            )
            spread = (
                press_spreads.get(specification)
                if press_spreads is not None
                else None
            )
            if spread is None:
                raise RuntimeError(
                    f"print run id={row.id}: no press spread for specification",
                )
            imposition = Imposition(
                spread=spread,
                press_sheet=sheet,
                edges=specification.edges,
            )
            run = PrintRun(
                PrintRunID(row.id),
                imposition,
                row.required_count,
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
        return tuple(runs)

    def save_all_for_order(
        self,
        order_id: OrderID,
        pages: Sequence[tuple[PageSpecification, PrintRun]],
    ) -> None:
        """Replaces all print runs linked to the order.

        :param order_id: stored order id.
        :param pages: each product page spec and its print run, in page order.
        """
        part_ids = self._session.execute(
            select(PrintRunRow.part_id).where(
                PrintRunRow.order_id == order_id.value,
            ),
        ).scalars().all()

        self._session.execute(
            delete(PrintRunRow).where(PrintRunRow.order_id == order_id.value),
        )
        for part_id in part_ids:
            self._session.execute(delete(PartRow).where(PartRow.id == part_id))

        for position, (specification, run) in enumerate(pages):
            part_id = persist_page(
                self._session,
                specification,
                0,
                run.imposition.press_sheet,
                run.operations,
            )
            self._session.add(
                PrintRunRow(
                    order_id=order_id.value,
                    id=run.id.value,
                    position=position,
                    part_id=part_id,
                    required_count=run.page_needed,
                ),
            )