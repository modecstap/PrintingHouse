"""Declarative base and registration of every mapped table."""

from backend.storage.base import Base

__all__ = ["Base"]
from backend.storage.base_markup import tables as _base_markup_tables  # noqa: F401
from backend.storage.equipment import tables as _equipment_tables  # noqa: F401
from backend.storage.edges import tables as _edges_tables  # noqa: F401
from backend.storage.format import tables as _format_tables  # noqa: F401
from backend.storage.chroma import tables as _chroma_tables  # noqa: F401
from backend.storage.coating import tables as _coating_tables  # noqa: F401
from backend.storage.materials import tables as _materials_tables  # noqa: F401
from backend.storage.order import tables as _order_tables  # noqa: F401
from backend.storage.order.print_run import tables as _print_run_tables  # noqa: F401
from backend.storage.personal import tables as _personal_tables  # noqa: F401
from backend.storage.reference import tables as _reference_tables  # noqa: F401
from backend.storage.user import tables as _user_tables  # noqa: F401
