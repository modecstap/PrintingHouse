"""Database bootstrap wait loop against local ``PH`` and classified retries."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import pytest
from sqlalchemy.exc import OperationalError

from backend.storage.database import Database, DatabaseConfigError
from backend.storage.db_config import DBConfig
from backend.test.storage.conftest import PH_CONFIG


__all__ = [
    "test_wait_for_connection_succeeds_on_ph",
    "test_wait_for_connection_retries_without_sqlstate",
    "test_wait_for_connection_fail_fast_invalid_password",
    "test_database_config_error_message_safe",
]

_UNIT_CONFIG = DBConfig(
    user="u",
    password="secret",
    host="localhost",
    port=5432,
    db_name="test",
)


def test_wait_for_connection_succeeds_on_ph():
    """``wait_for_connection`` completes when Postgres accepts ``SELECT 1``."""
    asyncio.run(Database(PH_CONFIG).wait_for_connection())


def test_wait_for_connection_retries_without_sqlstate():
    """Connection errors without ``sqlstate`` sleep once then succeed."""
    database = Database(_UNIT_CONFIG)
    attempts = {"count": 0}

    def ping() -> None:
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise ConnectionRefusedError(111, "Connection refused")

    database._ping = ping  # type: ignore[method-assign]

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        asyncio.run(database.wait_for_connection())

    assert attempts["count"] == 2
    assert slept == [1]


def test_wait_for_connection_fail_fast_invalid_password():
    """``28P01`` disposes the engine and raises ``DatabaseConfigError`` without sleeping."""
    database = Database(_UNIT_CONFIG)

    class _Orig:
        sqlstate = "28P01"

        def __str__(self) -> str:
            return 'password authentication failed for user "u"'

    def ping() -> None:
        raise OperationalError("stmt", {}, _Orig())

    database._ping = ping  # type: ignore[method-assign]

    dispose_calls: list[bool] = []
    real_dispose = database.engine.dispose

    def tracking_dispose() -> None:
        dispose_calls.append(True)
        real_dispose()

    database.engine.dispose = tracking_dispose  # type: ignore[method-assign]

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        with pytest.raises(DatabaseConfigError):
            asyncio.run(database.wait_for_connection())

    assert dispose_calls == [True]
    assert slept == []


def test_database_config_error_message_safe():
    """``DatabaseConfigError`` names configuration rejection without URL or password."""
    database = Database(_UNIT_CONFIG)

    class _Orig:
        sqlstate = "3D000"

        def __str__(self) -> str:
            return 'database "missing" does not exist'

    def ping() -> None:
        raise OperationalError("stmt", {}, _Orig())

    database._ping = ping  # type: ignore[method-assign]
    database.engine.dispose = lambda: None  # type: ignore[method-assign]

    async def fake_sleep(seconds: float) -> None:
        raise AssertionError("should not sleep")

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        with pytest.raises(DatabaseConfigError) as raised:
            asyncio.run(database.wait_for_connection())

    message = str(raised.value)
    assert "database configuration rejected" in message
    assert "postgres://" not in message
    assert "secret" not in message