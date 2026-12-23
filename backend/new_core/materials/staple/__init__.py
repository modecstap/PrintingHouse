"""Staple material catalog."""

from backend.new_core.materials.staple.factory import StapleFactory
from backend.new_core.materials.staple.staple import Staple, StapleID
from backend.new_core.materials.staple.repository import (
    StapleIdOccupied,
    StapleNotFound,
    StapleInUse,
    StapleRepository,
)
from backend.new_core.materials.staple.service import StapleCatalog


__all__ = [
    "Staple",
    "StapleCatalog",
    "StapleFactory",
    "StapleID",
    "StapleIdOccupied",
    "StapleNotFound",
    "StapleInUse",
    "StapleRepository",
]
