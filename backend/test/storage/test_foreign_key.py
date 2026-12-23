"""Unit tests for foreign-key flush helper."""

from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError

from backend.new_core.coating import Coating, CoatingInUse
from backend.storage.foreign_key import flush_or_raise_in_use


class _Orig:
    def __init__(self, sqlstate: str | None) -> None:
        self.sqlstate = sqlstate


class _FakeSession:
    def __init__(self, flush_error: IntegrityError | None = None) -> None:
        self._flush_error = flush_error
        self.flush_called = False

    def flush(self) -> None:
        self.flush_called = True
        if self._flush_error is not None:
            raise self._flush_error


def test_flush_or_raise_in_use_success() -> None:
    """A successful flush does not raise."""
    session = _FakeSession()
    flush_or_raise_in_use(session, CoatingInUse(Coating("x")))
    assert session.flush_called


def test_flush_or_raise_in_use_maps_foreign_key_to_in_use() -> None:
    """FK sqlstate 23503 is mapped to the supplied in-use error."""
    integrity = IntegrityError("stmt", {}, _Orig("23503"))
    session = _FakeSession(integrity)
    in_use = CoatingInUse(Coating("Матовая"))
    with pytest.raises(CoatingInUse) as raised:
        flush_or_raise_in_use(session, in_use)
    assert raised.value is in_use
    assert raised.value.__cause__ is integrity


def test_flush_or_raise_in_use_reraises_non_foreign_key_integrity_error() -> None:
    """Non-FK integrity errors propagate unchanged."""
    integrity = IntegrityError("stmt", {}, _Orig("23505"))
    session = _FakeSession(integrity)
    with pytest.raises(IntegrityError) as raised:
        flush_or_raise_in_use(session, CoatingInUse(Coating("x")))
    assert raised.value is integrity