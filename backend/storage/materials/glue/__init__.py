"""Glues. catalog."""

from backend.storage.materials.glue.repository import SqlGlueRepository
from backend.storage.materials.glue.tables import GlueRow

__all__ = ["GlueRow", "SqlGlueRepository"]
