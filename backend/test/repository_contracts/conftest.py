"""Fixtures for repository contract tests."""

from __future__ import annotations

import pytest
from sqlalchemy import event
from sqlalchemy.orm import Session

from backend.storage.database import Database
from backend.test.storage.conftest import (
    _restart_id_sequences,
    _truncate_all,
    ph_database,
)

__all__ = ["db_session", "ph_database"]


@pytest.fixture(scope="session")
def _contracts_tables_cleared(ph_database: Database) -> None:
    """TRUNCATE leftover rows from storage tests in this pytest process.

    B1 only rolls back this Session's outer transaction; it cannot hide
    rows already committed by ``backend/test/storage`` earlier in the same run.
    Created on first contract ``db_session``, after those storage tests.
    """
    session = ph_database.session_factory()
    try:
        _truncate_all(session)
    finally:
        session.close()


@pytest.fixture
def db_session(  # pylint: disable=redefined-outer-name
    ph_database: Database,
    _contracts_tables_cleared: None,
) -> Session:
    """Session bound to an outer transaction that rolls back after the test.

    B1: all contract writes go through this Session (including
    ``CommitAfterMutation``), so SAVEPOINT + outer rollback isolates without
    TRUNCATE. Sequences are restarted separately because ``nextval`` is not
    rolled back.

    :param ph_database: the ph database.
    :param _contracts_tables_cleared: one-time TRUNCATE before the first contract test.

    :return: the Session result.
    """
    connection = ph_database.engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False)
    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(sess, trans) -> None:
        if trans.nested and trans._parent is not None and not trans._parent.nested:
            sess.begin_nested()

    try:
        _restart_id_sequences(session)
        yield session
    finally:
        event.remove(session, "after_transaction_end", restart_savepoint)
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()
