"""laminator catalog."""

from backend.storage.equipment.laminator.repository import SqlLaminatorRepository
from backend.storage.equipment.laminator.tables import LaminatorRow

__all__ = ["LaminatorRow", "SqlLaminatorRepository"]
