"""Errors raised while building or pricing print runs."""

from __future__ import annotations

__all__ = ["UnsupportedRunOperation"]


class UnsupportedRunOperation(Exception):
    """Reports that a run operation type has no pricing strategy."""

    def __init__(self, operation_type: str) -> None:
        """Builds the error text.

        :param operation_type: name of the unsupported operation class.
        """
        super().__init__(f"Unsupported run operation type: {operation_type}")