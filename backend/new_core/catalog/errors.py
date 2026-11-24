"""Persistence errors for entity repositories (id already stored)."""


__all__ = ["CatalogIdOccupied"]

class CatalogIdOccupied(Exception):
    """Reports that a catalog id is already stored."""
