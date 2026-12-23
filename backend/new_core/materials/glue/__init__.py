"""Glue material catalog."""

from backend.new_core.materials.glue.factory import GlueFactory
from backend.new_core.materials.glue.glue import Glue, GlueID
from backend.new_core.materials.glue.repository import (
    GlueIdOccupied,
    GlueNotFound,
    GlueInUse,
    GlueRepository,
)
from backend.new_core.materials.glue.service import GlueCatalog


__all__ = [
    "Glue",
    "GlueCatalog",
    "GlueFactory",
    "GlueID",
    "GlueIdOccupied",
    "GlueNotFound",
    "GlueInUse",
    "GlueRepository",
]
