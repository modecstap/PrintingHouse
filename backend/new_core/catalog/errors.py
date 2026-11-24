"""Persistence errors for catalog repositories."""

from __future__ import annotations

from typing import Literal

__all__ = [
    "CatalogIdOccupied",
    "CatalogNotFound",
    "CatalogStoreOperation",
]

CatalogStoreOperation = Literal["take", "replace", "delete"]


class CatalogNotFound(Exception):
    """Reports that a catalog row with this id is missing."""


class CatalogIdOccupied(Exception):
    """Reports that a catalog id is already stored."""