"""SQL implementation of ``EdgesRepository``."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.edges import Edges, EdgesNotFound, EdgesTripleExists, EdgesInUse
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.edges.tables import EdgesRow


__all__ = ["SqlEdgesRepository"]


class SqlEdgesRepository:
    """Loads and stores edges rows in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def all(self) -> tuple[Edges, ...]:
        """Returns every stored edges row.

        :return: the tuple[Edges, ...] result.
        """
        stmt = select(EdgesRow).order_by(EdgesRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            Edges(name=row.name, bleeds=row.bleeds, spacing=row.spacing)
            for row in rows
        )

    def new(self, edges: Edges) -> None:
        """Inserts a new row or rejects a duplicate triple.

        :param edges: the edges value.

        :raises EdgesTripleExists: if a matching row already exists.
        """
        if self._matching_row(edges) is not None:
            raise EdgesTripleExists(edges)
        row = EdgesRow(
            name=edges.name,
            bleeds=edges.bleeds,
            spacing=edges.spacing,
        )
        self._session.add(row)
        self._session.flush()

    def delete(self, edges: Edges) -> None:
        """Removes the row matching this edges value.

        :param edges:

        :raises EdgesNotFound: if there is no matching row.
        """
        row = self._matching_row(edges)
        if row is None:
            raise EdgesNotFound("delete", edges)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, EdgesInUse(edges))

    def find_or_add(self, edges: Edges) -> int:
        """Returns an existing row matching this value or inserts one.

        :param edges: the edges value.

        :return: the table primary key.
        """
        row = self._matching_row(edges)
        if row is not None:
            return row.id
        row = EdgesRow(
            name=edges.name,
            bleeds=edges.bleeds,
            spacing=edges.spacing,
        )
        self._session.add(row)
        self._session.flush()
        return row.id

    def id_of(self, edges: Edges) -> int:
        """Returns the catalog id for this edges value.

        :param edges: the edges value.

        :raises EdgesNotFound: if there is no matching row.

        :return: the table primary key.
        """
        row = self._matching_row(edges)
        if row is None:
            raise EdgesNotFound("take", edges)
        return row.id

    def edges_from_row_id(self, edges_id: int) -> Edges:
        """Loads edges by catalog table id.

        :param edges_id: ``edges.id``.

        :raises RuntimeError: if the row is missing (broken FK).

        :return: the Edges value.
        """
        row = self._session.get(EdgesRow, edges_id)
        if row is None:
            raise RuntimeError(f"edges.id={edges_id} missing")
        return Edges(name=row.name, bleeds=row.bleeds, spacing=row.spacing)

    def _matching_row(self, edges: Edges) -> EdgesRow | None:
        """Returns the row matching this edges value, if any.

        :param edges: the edges value.

        :return: the EdgesRow or None.
        """
        stmt = (
            select(EdgesRow)
            .where(
                EdgesRow.name == edges.name,
                EdgesRow.bleeds == edges.bleeds,
                EdgesRow.spacing == edges.spacing,
            )
            .limit(1)
        )
        return self._session.execute(stmt).scalars().first()