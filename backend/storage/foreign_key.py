"""Maps SQL foreign-key violations on flush to domain in-use errors."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

__all__ = ["flush_or_raise_in_use"]


def flush_or_raise_in_use(session: Session, error: BaseException) -> None:
    """Flushes pending ORM changes or maps FK violations to in-use errors.

    :param session: database session.
    :param error: domain error raised when a foreign key blocks the flush.

    :raises error: when flush hits a foreign-key violation.
    """
    try:
        session.flush()
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise error from exc
        raise