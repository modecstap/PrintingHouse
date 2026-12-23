"""Coating catalog tables and SQL repository."""

from backend.storage.coating.repository import SqlCoatingRepository
from backend.storage.coating.tables import CoatingRow

__all__ = ["CoatingRow", "SqlCoatingRepository"]