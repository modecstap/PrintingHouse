"""staple binder catalog."""

from backend.storage.equipment.staple_binder.repository import SqlStapleBinderRepository
from backend.storage.equipment.staple_binder.tables import StapleBinderRow

__all__ = ["StapleBinderRow", "SqlStapleBinderRepository"]
