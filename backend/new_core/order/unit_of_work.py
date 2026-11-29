"""Atomic persistence of orders."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, TypeVar

from backend.new_core.order.repository import OrderRepository

__all__ = [
    "T",
    "OrderUnitOfWork",
]

T = TypeVar("T")


class OrderUnitOfWork(Protocol):
    """Orders written in one transaction."""

    orders: OrderRepository

    def transaction(self, work: Callable[[], T]) -> T:
        """Runs work and rolls back stored rows on any exception.

        :param work: the work.

        :raises Exception: re-raises whatever work raised after rollback.
"""
        ...
