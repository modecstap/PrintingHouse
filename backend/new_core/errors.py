"""Domain and validation errors shared across new_core.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal


__all__ = [
    "InvalidPriceException",
    "InvalidInput",
    "CatalogIdOccupied",
    "StillReferenced",
    "CatalogNotFound",
    "CatalogStoreOperation",
]

class InvalidPriceException(Exception):
    """Invalid Price Exception.
    """
    pass


class InvalidInput(Exception):
    """Invalid Input.
    """
    def __init__(self, subject: str, reason: str | Sequence[str]) -> None:
        """Stores the rejected data and why it was rejected.

        :param subject: the name of the rejected data.
        :param reason: why that data is rejected. A sequence lists every
        """
        if not isinstance(reason, str):
            reason = "; ".join(reason)
        self.subject = subject
        self.reason = reason
        super().__init__(f"{subject}: {reason}")


CatalogStoreOperation = Literal["take", "replace", "delete"]


class CatalogNotFound(Exception):
    """Reports that a catalog row with this id is missing."""


class CatalogIdOccupied(Exception):
    """Reports that a catalog id is already stored."""


class StillReferenced(Exception):
    """delete refused because another row still references this object"""
