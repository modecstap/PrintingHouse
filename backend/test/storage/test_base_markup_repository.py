"""``SqlBaseMarkupRepository`` against PostgreSQL ``PH``."""

from __future__ import annotations

from sqlalchemy.orm import Session

from backend.new_core.base_markup.base_markups import BaseMarkups
from backend.new_core.values.percent import Percent
from backend.storage.base_markup.repository import SqlBaseMarkupRepository

__all__ = [
    "test_load_returns_none_when_empty",
    "test_save_then_load_round_trips",
    "test_second_save_overwrites_stored_triple",
]


def test_load_returns_none_when_empty(db_session: Session) -> None:
    """``load`` on an empty table returns ``None``.

    :param db_session: clean PostgreSQL session.
    """
    assert SqlBaseMarkupRepository(db_session).load() is None


def test_save_then_load_round_trips(db_session: Session) -> None:
    """Persisted markups are returned unchanged by ``load``.

    :param db_session: clean PostgreSQL session.
    """
    repo = SqlBaseMarkupRepository(db_session)
    markups = BaseMarkups(
        Percent(10),
        Percent(-5),
        Percent(0),
    )
    repo.save(markups)
    db_session.commit()
    assert repo.load() == markups


def test_second_save_overwrites_stored_triple(db_session: Session) -> None:
    """A second ``save`` replaces the singleton row.

    :param db_session: clean PostgreSQL session.
    """
    repo = SqlBaseMarkupRepository(db_session)
    first = BaseMarkups(Percent(1), Percent(2), Percent(3))
    second = BaseMarkups(Percent(40), Percent(50), Percent(60))
    repo.save(first)
    db_session.commit()
    repo.save(second)
    db_session.commit()
    assert repo.load() == second