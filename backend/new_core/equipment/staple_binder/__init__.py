"""Staple binder equipment catalog."""

from backend.new_core.equipment.staple_binder.factory import StapleBinderFactory
from backend.new_core.equipment.staple_binder.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder.repository import (
    StapleBinderIdOccupied,
    StapleBinderNotFound,
    StapleBinderInUse,
    StapleBinderRepository,
)
from backend.new_core.equipment.staple_binder.service import StapleBinderCatalog


__all__ = [
    "StapleBinder",
    "StapleBinderCatalog",
    "StapleBinderFactory",
    "StapleBinderID",
    "StapleBinderIdOccupied",
    "StapleBinderNotFound",
    "StapleBinderInUse",
    "StapleBinderRepository",
]
