"""Maps equipment and staff catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.values import Money
from backend.server.chroma.mapping import chroma_from_dto, chroma_to_dto
from backend.server.coating.mapping import coating_from_dto, coating_to_dto
from backend.server.edges.mapping import edges_from_dto, edges_to_dto
from backend.server.format.mapping import format_from_dto, format_to_dto
from backend.server.materials.film.mapping import (
    film_from_write_dto,
    film_replace_from_dto,
    film_to_read_dto,
)
from backend.server.materials.glue.mapping import (
    glue_from_write_dto,
    glue_replace_from_dto,
    glue_to_read_dto,
)
from backend.server.materials.sheet.mapping import (
    sheet_from_read_dto,
    sheet_from_write_dto,
    sheet_replace_from_dto,
    sheet_to_read_dto,
)
from backend.server.materials.spring.mapping import (
    spring_from_write_dto,
    spring_replace_from_dto,
    spring_to_read_dto,
)
from backend.server.materials.staple.mapping import (
    staple_from_write_dto,
    staple_replace_from_dto,
    staple_to_read_dto,
)
from backend.server.equipment.cutter.mapping import (
    cutter_from_dto,
    cutter_from_write_dto,
    cutter_replace_from_dto,
    cutter_to_dto,
)
from backend.server.equipment.glue_binder.mapping import (
    glue_binder_from_dto,
    glue_binder_from_write_dto,
    glue_binder_replace_from_dto,
    glue_binder_to_dto,
)
from backend.server.equipment.laminator.mapping import (
    laminator_from_dto,
    laminator_from_write_dto,
    laminator_replace_from_dto,
    laminator_to_dto,
)
from backend.server.equipment.printer.mapping import (
    printer_from_dto,
    printer_from_write_dto,
    printer_replace_from_dto,
    printer_to_dto,
)
from backend.server.equipment.spiral_binder.mapping import (
    spiral_binder_from_dto,
    spiral_binder_from_write_dto,
    spiral_binder_replace_from_dto,
    spiral_binder_to_dto,
)
from backend.server.equipment.staple_binder.mapping import (
    staple_binder_from_dto,
    staple_binder_from_write_dto,
    staple_binder_replace_from_dto,
    staple_binder_to_dto,
)
from backend.server.personal.cutter_operator.mapping import (
    cutter_operator_from_dto,
    cutter_operator_replace_from_dto,
)
from backend.server.personal.die_cutter_operator.mapping import (
    die_cut_operator_from_dto,
    die_cut_operator_replace_from_dto,
)
from backend.server.personal.glue_operator.mapping import (
    glue_operator_from_dto,
    glue_operator_replace_from_dto,
)
from backend.server.personal.laminator_operator.mapping import (
    laminator_operator_from_dto,
    laminator_operator_replace_from_dto,
)
from backend.server.personal.mapping import operator_from_write_dto, operator_to_dto
from backend.server.personal.press_operator.mapping import (
    press_operator_from_dto,
    press_operator_replace_from_dto,
)
from backend.server.personal.spiral_operator.mapping import (
    spiral_operator_from_dto,
    spiral_operator_replace_from_dto,
)
from backend.server.personal.staple_operator.mapping import (
    staple_operator_from_dto,
    staple_operator_replace_from_dto,
)

from backend.server.decimal_input import decimal_from_amount_str


__all__ = [
    "printer_to_dto",
    "printer_from_dto",
    "printer_from_write_dto",
    "laminator_to_dto",
    "laminator_from_dto",
    "laminator_from_write_dto",
    "cutter_to_dto",
    "cutter_from_dto",
    "cutter_from_write_dto",
    "operator_to_dto",
    "press_operator_from_dto",
    "operator_from_write_dto",
    "laminator_operator_from_dto",
    "cutter_operator_from_dto",
    "die_cut_operator_from_dto",
    "printer_replace_from_dto",
    "laminator_replace_from_dto",
    "cutter_replace_from_dto",
    "press_operator_replace_from_dto",
    "laminator_operator_replace_from_dto",
    "cutter_operator_replace_from_dto",
    "die_cut_operator_replace_from_dto",
    "film_to_read_dto",
    "film_from_write_dto",
    "film_replace_from_dto",
    "spring_to_read_dto",
    "spring_from_write_dto",
    "spring_replace_from_dto",
    "sheet_to_read_dto",
    "sheet_from_write_dto",
    "sheet_replace_from_dto",
    "sheet_from_read_dto",
    "edges_from_dto",
    "edges_to_dto",
    "chroma_from_dto",
    "chroma_to_dto",
    "coating_from_dto",
    "coating_to_dto",
    "format_from_dto",
    "format_to_dto",
    "staple_to_read_dto",
    "staple_from_write_dto",
    "staple_replace_from_dto",
    "glue_to_read_dto",
    "glue_from_write_dto",
    "glue_replace_from_dto",
    "staple_binder_to_dto",
    "staple_binder_from_dto",
    "staple_binder_from_write_dto",
    "staple_binder_replace_from_dto",
    "glue_binder_to_dto",
    "glue_binder_from_dto",
    "glue_binder_from_write_dto",
    "glue_binder_replace_from_dto",
    "spiral_binder_to_dto",
    "spiral_binder_from_dto",
    "spiral_binder_from_write_dto",
    "spiral_binder_replace_from_dto",
    "staple_operator_from_dto",
    "staple_operator_replace_from_dto",
    "glue_operator_from_dto",
    "glue_operator_replace_from_dto",
    "spiral_operator_from_dto",
    "spiral_operator_replace_from_dto",
]

def _money(amount: str) -> Money:
    """Handles money.

    :param amount: the amount.

    :return: the Money result.
    """
    return Money(decimal_from_amount_str(amount))

