"""Company-wide default markup percents."""

from backend.new_core.base_markup.base_markups import (
    DEFAULT_BASE_MARKUPS,
    BaseMarkups,
)
from backend.new_core.base_markup.repository import BaseMarkupRepository
from backend.new_core.base_markup.service import BaseMarkupService


__all__ = [
    "BaseMarkups",
    "DEFAULT_BASE_MARKUPS",
    "BaseMarkupRepository",
    "BaseMarkupService",
]