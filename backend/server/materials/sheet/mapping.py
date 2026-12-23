"""Maps sheet catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.materials import Paper
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.server.format.mapping import format_from_dto, format_to_dto
from backend.server.materials.mapping import paper_from_dto, paper_to_dto
from backend.server.materials.sheet.dto import SheetDto, SheetReadDto

__all__ = [
    "sheet_to_read_dto",
    "sheet_from_write_dto",
    "sheet_replace_from_dto",
    "sheet_from_read_dto",
]


def sheet_to_read_dto(sheet: Sheet) -> SheetReadDto:
    """Handles sheet to read dto.

    :param sheet: the sheet.

    :return: the SheetReadDto result.
    """
    return SheetReadDto(
        id=sheet.id.value,
        paper=paper_to_dto(sheet.paper),
        format=format_to_dto(sheet.format),
    )


def sheet_from_write_dto(dto: SheetDto) -> tuple[Paper, Format]:
    """Handles sheet from write dto.

    :param dto: the dto.

    :return: the tuple[Paper, Format] result.
    """
    return paper_from_dto(dto.paper), format_from_dto(dto.format)


def sheet_replace_from_dto(sheet_id: int, dto: SheetDto) -> Sheet:
    """Handles sheet replace from dto.

    :param sheet_id: id of the sheet.
    :param dto: the dto.

    :return: the Sheet result.
    """
    paper, sheet_format = sheet_from_write_dto(dto)
    return Sheet(id=SheetID(sheet_id), paper=paper, format=sheet_format)


def sheet_from_read_dto(dto: SheetReadDto) -> Sheet:
    """Builds a domain sheet from a read DTO (id + paper + format).

    :param dto: the dto.

    :return: the Sheet result.
    """
    paper, sheet_format = sheet_from_write_dto(
        SheetDto(paper=dto.paper, format=dto.format),
    )
    return Sheet(id=SheetID(dto.id), paper=paper, format=sheet_format)