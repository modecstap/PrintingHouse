"""Staples. catalog."""

from backend.storage.materials.staple.repository import SqlStapleRepository
from backend.storage.materials.staple.tables import StapleRow

__all__ = ["StapleRow", "SqlStapleRepository"]
