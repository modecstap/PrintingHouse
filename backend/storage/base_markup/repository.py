"""SQL implementation of ``BaseMarkupRepository``."""

from __future__ import annotations

from sqlalchemy.orm import Session

from backend.new_core.base_markup.base_markups import BaseMarkups
from backend.new_core.values.percent import Percent
from backend.storage.base_markup.tables import BaseMarkupRow

__all__ = ["SqlBaseMarkupRepository"]

_BASE_MARKUP_ROW_ID = 1


class SqlBaseMarkupRepository:
    """Loads and stores the singleton base markup triple in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def load(self) -> BaseMarkups | None:
        """Returns the stored triple, or ``None`` when no row exists.

        :return: the ``BaseMarkups``, or ``None``.
        """
        row = self._session.get(BaseMarkupRow, _BASE_MARKUP_ROW_ID)
        if row is None:
            return None
        return _markups_from_row(row)

    def save(self, markups: BaseMarkups) -> None:
        """Inserts or replaces the singleton markup triple.

        :param markups: the values to persist.
        """
        row = self._session.get(BaseMarkupRow, _BASE_MARKUP_ROW_ID)
        if row is None:
            row = BaseMarkupRow(
                id=_BASE_MARKUP_ROW_ID,
                parts_markup=markups.parts.value,
                binding_markup=markups.binding.value,
                additional_work_markup=markups.additional_work.value,
            )
            self._session.add(row)
        else:
            row.parts_markup = markups.parts.value
            row.binding_markup = markups.binding.value
            row.additional_work_markup = markups.additional_work.value
        self._session.flush()


def _markups_from_row(row: BaseMarkupRow) -> BaseMarkups:
    """Maps a persistence row to the domain triple.

    :param row: stored row.

    :return: the ``BaseMarkups`` value.
    """
    return BaseMarkups(
        Percent(row.parts_markup),
        Percent(row.binding_markup),
        Percent(row.additional_work_markup),
    )