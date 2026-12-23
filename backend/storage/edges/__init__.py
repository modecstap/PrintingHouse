"""Edges catalog tables and SQL repository."""

from backend.storage.edges.repository import SqlEdgesRepository
from backend.storage.edges.tables import EdgesRow

__all__ = ["EdgesRow", "SqlEdgesRepository"]