"""Declarative base and registration of every mapped table."""

from backend.storage.base import Base

__all__ = ["Base"]
from backend.storage.base_markup import tables as _base_markup_tables  # noqa: F401
from backend.storage.chroma import ChromaRow as _chroma_row  # noqa: F401
from backend.storage.coating import CoatingRow as _coating_row  # noqa: F401
from backend.storage.edges import EdgesRow as _edges_row  # noqa: F401
from backend.storage.equipment.cutter import CutterRow as _cutter_row  # noqa: F401
from backend.storage.equipment.glue_binder import GlueBinderRow as _glue_binder_row  # noqa: F401
from backend.storage.equipment.laminator import LaminatorRow as _laminator_row  # noqa: F401
from backend.storage.equipment.printer import PrinterRow as _printer_row  # noqa: F401
from backend.storage.equipment.spiral_binder import SpiralBinderRow as _spiral_binder_row  # noqa: F401
from backend.storage.equipment.staple_binder import StapleBinderRow as _staple_binder_row  # noqa: F401
from backend.storage.format import FormatRow as _format_row  # noqa: F401
from backend.storage.materials.film import FilmRow as _film_row  # noqa: F401
from backend.storage.materials.glue import GlueRow as _glue_row  # noqa: F401
from backend.storage.materials.sheet import SheetRow as _sheet_row  # noqa: F401
from backend.storage.materials.spring import SpringRow as _spring_row  # noqa: F401
from backend.storage.materials.staple import StapleRow as _staple_row  # noqa: F401
from backend.storage.order import tables as _order_tables  # noqa: F401
from backend.storage.order.print_run import tables as _print_run_tables  # noqa: F401
from backend.storage.personal.cutter_operator import CutterOperatorRow as _cutter_operator_row  # noqa: F401
from backend.storage.personal.die_cutter_operator import (  # noqa: F401
    DieCutterOperatorRow as _die_cutter_operator_row,
)
from backend.storage.personal.glue_operator import GlueOperatorRow as _glue_operator_row  # noqa: F401
from backend.storage.personal.laminator_operator import (  # noqa: F401
    LaminatorOperatorRow as _laminator_operator_row,
)
from backend.storage.personal.press_operator import PressOperatorRow as _press_operator_row  # noqa: F401
from backend.storage.personal.spiral_operator import SpiralOperatorRow as _spiral_operator_row  # noqa: F401
from backend.storage.personal.staple_operator import StapleOperatorRow as _staple_operator_row  # noqa: F401
from backend.storage.reference import tables as _reference_tables  # noqa: F401
from backend.storage.user import tables as _user_tables  # noqa: F401