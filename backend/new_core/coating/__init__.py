"""Film surface coating catalog."""

from backend.new_core.coating.coating import Coating
from backend.new_core.coating.repository import (
    CoatingAlreadyExists,
    CoatingInUse,
    CoatingNotFound,
    CoatingRepository,
)
from backend.new_core.coating.service import CoatingCatalog


__all__ = [
    "Coating",
    "CoatingAlreadyExists",
    "CoatingCatalog",
    "CoatingInUse",
    "CoatingNotFound",
    "CoatingRepository",
]