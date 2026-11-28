"""SQL repository proxy that commits after mutating protocol calls."""

from __future__ import annotations

from sqlalchemy.orm import Session

_MUTATING_METHODS = frozenset({"save", "replace", "delete", "new"})

__all__ = ["CommitAfterMutation"]


class CommitAfterMutation:
    """Delegates to a SQL repository and commits the session after mutations."""

    def __init__(self, inner: object, session: Session) -> None:
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "_session", session)

    def __getattr__(self, name: str) -> object:
        attr = getattr(self._inner, name)
        if name not in _MUTATING_METHODS or not callable(attr):
            return attr

        def bound(*args: object, **kwargs: object) -> object:
            result = attr(*args, **kwargs)
            self._session.commit()
            return result

        return bound