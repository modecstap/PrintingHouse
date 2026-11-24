"""Shared insert and update helpers for operator SQL rows."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

__all__ = [
    "save_operator_row",
    "replace_operator_row",
]

IdT = TypeVar("IdT")


def save_operator_row(
    session: Session,
    row: object,
    operator_id: IdT,
    occupied: Callable[[str, IdT], BaseException],
) -> None:
    """Inserts an operator row or maps id conflicts to occupied errors.

    :param session: database session.
    :param row: mapped row to insert.
    :param operator_id: id passed to ``occupied`` on conflict.
    :param occupied: builds the domain occupied error.

    :raises occupied: when the operation fails.
    """
    try:
        session.add(row)
        session.flush()
    except IntegrityError as exc:
        raise occupied("save", operator_id) from exc


def replace_operator_row(
    session: Session,
    row: object | None,
    operator: object,
    not_found: Callable[[str, object], BaseException],
) -> None:
    """Updates name and salary on an existing operator row.

    :param session:
    :param row: mapped row or ``None`` when missing.
    :param operator: domain operator with ``id``, ``name``, and
        ``salary_by_operation``.
    :param not_found: builds the domain missing-row error.

    :raises not_found: when ``row`` is ``None``.
    """
    if row is None:
        raise not_found("replace", operator.id)
    row.name = operator.name
    row.salary_by_operation = operator.salary_by_operation.amount
    session.flush()
