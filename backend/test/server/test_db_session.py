"""Unit tests for :func:`backend.server.dependencies.get_db_session`."""

from __future__ import annotations

from backend.server.dependencies import get_db_session

__all__ = [
    "test_get_db_session_commits_after_success",
    "test_get_db_session_rolls_back_on_error",
]


class _RecordingSession:
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True

    def close(self) -> None:
        self.closed = True


class _FakeDatabase:
    def __init__(self, session: _RecordingSession) -> None:
        self._session = session

    def session_factory(self) -> _RecordingSession:
        return self._session


def test_get_db_session_commits_after_success() -> None:
    """Closing the generator after yield commits and closes the session."""
    session = _RecordingSession()
    gen = get_db_session(_FakeDatabase(session))
    assert next(gen) is session
    try:
        next(gen)
    except StopIteration:
        pass
    assert session.committed is True
    assert session.rolled_back is False
    assert session.closed is True


def test_get_db_session_rolls_back_on_error() -> None:
    """An exception thrown into the generator rolls back without committing."""
    session = _RecordingSession()
    gen = get_db_session(_FakeDatabase(session))
    next(gen)
    try:
        gen.throw(RuntimeError("boom"))
    except RuntimeError:
        pass
    assert session.committed is False
    assert session.rolled_back is True
    assert session.closed is True