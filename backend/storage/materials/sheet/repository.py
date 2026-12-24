"""SQL implementation of ``SheetRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.format import Format
from backend.new_core.materials import Paper
from backend.new_core.materials import PaperDensity
from backend.new_core.materials import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet.factory import SheetFactory
from backend.new_core.materials.sheet import (
    SheetIdOccupied,
    SheetNotFound, SheetInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.format import SqlFormatRepository
from backend.storage.materials.sheet.tables import SheetRow


__all__ = ["SqlSheetRepository"]

class SqlSheetRepository:
    """Loads and stores sheets in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, sheet_id: SheetID) -> Sheet:
        """Returns the sheet with this id.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: if there is no sheet.

        :return: the Sheet result.
        """
        row = self._session.get(SheetRow, sheet_id.value)
        if row is None:
            raise SheetNotFound("take", sheet_id)
        return self._sheet_from_row(row, sheet_id)

    def take_all(self) -> tuple[Sheet, ...]:
        """Returns every stored sheet.

        :return: the tuple[Sheet, ...] result.
        """
        stmt = select(SheetRow).order_by(SheetRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(self._sheet_from_row(row, SheetID(row.id)) for row in rows)

    def next_id(self) -> SheetID:
        """Returns the next sheet id from the store sequence.

        :return: the SheetID result.
        """
        value = self._session.execute(
            text("SELECT nextval('sheet_id_seq')"),
        ).scalar_one()
        return SheetID(int(value))

    def save(self, sheet: Sheet) -> None:
        """Stores the sheet under its id.

        :param sheet:

        :raises SheetIdOccupied: if that id is already stored.
        """
        format_id = SqlFormatRepository(self._session).find_or_add(sheet.format)
        paper = sheet.paper
        try:
            row = SheetRow(
                id=sheet.id.value,
                paper_density=paper.density.value,
                paper_thickness=paper.thickness,
                paper_type=paper.type.value,
                paper_price_per_kilo=paper.price_per_kilo.amount,
                format_id=format_id,
            )
            self._session.add(row)
            self._session.flush()
        except IntegrityError as exc:
            raise SheetIdOccupied("save", sheet.id) from exc

    def replace(self, sheet: Sheet) -> None:
        """Overwrites non-id fields of an existing sheet.

        :param sheet:

        :raises SheetNotFound: if there is no sheet with this id.
        """
        row = self._session.get(SheetRow, sheet.id.value)
        if row is None:
            raise SheetNotFound("replace", sheet.id)
        row.paper_density = sheet.paper.density.value
        row.paper_thickness = sheet.paper.thickness
        row.paper_type = sheet.paper.type.value
        row.paper_price_per_kilo = sheet.paper.price_per_kilo.amount
        row.format_id = SqlFormatRepository(self._session).find_or_add(
            sheet.format,
        )
        self._session.flush()

    def delete(self, sheet_id: SheetID) -> None:
        """Removes the sheet with this id.

        :param sheet_id:

        :raises SheetNotFound: if there is no sheet.
        """
        row = self._session.get(SheetRow, sheet_id.value)
        if row is None:
            raise SheetNotFound("delete", sheet_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, SheetInUse(sheet_id))

    def distinct_paper_types(self) -> tuple[str, ...]:
        """Returns unique paper type names across stored sheets.

        :return: the tuple[str, ...] result.
        """
        stmt = (
            select(SheetRow.paper_type)
            .distinct()
            .order_by(SheetRow.paper_type)
        )
        raw_names = self._session.execute(stmt).scalars().all()
        seen: set[str] = set()
        canonical: list[str] = []
        for raw in raw_names:
            value = PaperType(raw).value
            if value in seen:
                continue
            seen.add(value)
            canonical.append(value)
        return tuple(sorted(canonical))

    def distinct_paper_densities(self) -> tuple[int, ...]:
        """Returns unique paper densities across stored sheets.

        :return: the tuple[int, ...] result.
        """
        stmt = (
            select(SheetRow.paper_density)
            .distinct()
            .order_by(SheetRow.paper_density)
        )
        return tuple(self._session.execute(stmt).scalars().all())

    def _sheet_from_row(self, row: SheetRow, sheet_id: SheetID) -> Sheet:
        """Handles sheet from row.

        :param row: the row.
        :param sheet_id: id of the sheet.

        :return: the Sheet result.
        """
        sheet_format = SqlFormatRepository(self._session).format_from_row_id(
            row.format_id,
        )
        return SheetFactory.rehydrate(
            sheet_id,
            Paper(
                density=PaperDensity(row.paper_density),
                thickness=row.paper_thickness,
                type=PaperType(row.paper_type),
                price_per_kilo=Money(row.paper_price_per_kilo),
            ),
            sheet_format,
        )
