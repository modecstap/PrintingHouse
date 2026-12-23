"""Maps equipment and staff catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from backend.new_core.format import Format
from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.coating import Coating
from backend.new_core.values import Percent
from backend.new_core.materials.film import (
    Film,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.materials.film import FilmDensity
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials import Paper
from backend.new_core.materials import PaperDensity
from backend.new_core.materials import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.values import Money
from backend.server.chroma.mapping import chroma_from_dto, chroma_to_dto
from backend.server.coating.mapping import coating_from_dto, coating_to_dto
from backend.server.edges.mapping import edges_from_dto, edges_to_dto
from backend.server.format.dto import FormatDto
from backend.server.format.mapping import format_from_dto, format_to_dto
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
from backend.server.schemas import (
    FilmPacketDto,
    FilmReadDto,
    FilmRollDto,
    SpringBobbinDto,
    SpringDto,
    SpringReadDto,
    SpringStripDto,
    OperatorDto,
    OperatorWriteDto,
    PaperDto,
    SheetDto,
    SheetReadDto,
    StapleReadDto,
    StapleWriteDto,
    GlueReadDto,
    GlueWriteDto,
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


def operator_to_dto(operator: PressOperator | LaminatorOperator |
                    CutterOperator | DieCutterOperator) -> OperatorDto:
    """Handles operator to dto.

    :param operator: the operator.

    :return: the OperatorDto result.
    """
    return OperatorDto(
        id=operator.id.value,
        name=operator.name,
        salary_by_operation=str(operator.salary_by_operation.amount),
    )


def press_operator_from_dto(dto: OperatorDto) -> PressOperator:
    """Handles press operator from dto.

    :param dto: the dto.

    :return: the PressOperator result.
    """
    return PressOperator(
        id=PressOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def operator_from_write_dto(dto: OperatorWriteDto) -> tuple[str, Money]:
    """Handles operator from write dto.

    :param dto: the dto.

    :return: the tuple[str, Money] result.
    """
    return dto.name, _money(dto.salary_by_operation)


def laminator_operator_from_dto(dto: OperatorDto) -> LaminatorOperator:
    """Handles laminator operator from dto.

    :param dto: the dto.

    :return: the LaminatorOperator result.
    """
    return LaminatorOperator(
        id=LaminatorOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def cutter_operator_from_dto(dto: OperatorDto) -> CutterOperator:
    """Handles cutter operator from dto.

    :param dto: the dto.

    :return: the CutterOperator result.
    """
    return CutterOperator(
        id=CutterOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def die_cut_operator_from_dto(dto: OperatorDto) -> DieCutterOperator:
    """Handles die cut operator from dto.

    :param dto: the dto.

    :return: the DieCutterOperator result.
    """
    return DieCutterOperator(
        id=DieCutterOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def press_operator_replace_from_dto(
        operator_id: int,
        dto: OperatorDto) -> PressOperator:
    """Handles press operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the PressOperator result.
    """
    parsed = press_operator_from_dto(dto)
    return replace(parsed, id=PressOperatorID(operator_id))


def laminator_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> LaminatorOperator:
    """Handles laminator operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the LaminatorOperator result.
    """
    parsed = laminator_operator_from_dto(dto)
    return replace(parsed, id=LaminatorOperatorID(operator_id))


def cutter_operator_replace_from_dto(
        operator_id: int,
        dto: OperatorDto) -> CutterOperator:
    """Handles cutter operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the CutterOperator result.
    """
    parsed = cutter_operator_from_dto(dto)
    return replace(parsed, id=CutterOperatorID(operator_id))


def die_cut_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> DieCutterOperator:
    """Handles die cut operator replace from dto.

    :param operator_id: id of the operator.
    :param dto: the dto.

    :return: the DieCutterOperator result.
    """
    parsed = die_cut_operator_from_dto(dto)
    return replace(parsed, id=DieCutterOperatorID(operator_id))


def film_to_read_dto(film: Film) -> FilmReadDto:
    """Handles film to read dto.

    :param film: the film.

    :return: the FilmReadDto result.
    """
    if isinstance(film, RollFilm):
        return FilmReadDto(
            id=film.id.value,
            name=film.name,
            kind="ROLL",
            price=str(film.price.amount),
            density=film.density.value,
            coating=coating_to_dto(film.coating),
            format=None,
        )
    assert isinstance(film, PacketFilm)
    return FilmReadDto(
        id=film.id.value,
        name=film.name,
        kind="PACKET",
        price=str(film.price.amount),
        density=film.density.value,
        coating=coating_to_dto(film.coating),
        format=format_to_dto(film.format),
    )


def film_from_write_dto(
    dto: FilmRollDto | FilmPacketDto,
) -> tuple[str, Money, int, Coating, LaminateKind, Format | None]:
    """Handles film from write dto.

    :param dto: the dto.

    :return: name, price, density, coating, kind, and optional packet format.
    """
    coating = coating_from_dto(dto.coating)
    common = (
        dto.name,
        _money(dto.price),
        dto.density,
        coating,
    )
    if isinstance(dto, FilmRollDto):
        return (*common, LaminateKind.ROLL, None)
    return (
        *common,
        LaminateKind.PACKET,
        format_from_dto(dto.format),
    )


def film_replace_from_dto(film_id: int, dto: FilmRollDto | FilmPacketDto) -> Film:
    """Handles film replace from dto.

    :param film_id: id of the film.
    :param dto: the dto.

    :return: the Film result.
    """
    name, price, density, coating, kind, packet_format = film_from_write_dto(dto)
    film_density = FilmDensity(density)
    film_id_obj = FilmID(film_id)
    if kind is LaminateKind.ROLL:
        return RollFilm(
            id=film_id_obj,
            name=name,
            price=price,
            density=film_density,
            coating=coating,
        )
    assert packet_format is not None
    return PacketFilm(
        id=film_id_obj,
        name=name,
        price=price,
        density=film_density,
        coating=coating,
        format=packet_format,
    )


def spring_to_read_dto(spring: Spring) -> SpringReadDto:
    """Maps a domain spring to a read DTO.

    :param spring: the spring.

    :return: the SpringReadDto result.
    """
    if isinstance(spring, BobbinSpring):
        return SpringReadDto(
            id=spring.id.value,
            name=spring.name,
            kind="BOBBIN",
            price=str(spring.price.amount),
            diameter=spring.diameter,
            length=None,
        )
    assert isinstance(spring, StripSpring)
    return SpringReadDto(
        id=spring.id.value,
        name=spring.name,
        kind="STRIP",
        price=str(spring.price.amount),
        diameter=spring.diameter,
        length=spring.length,
    )


def spring_from_write_dto(
    dto: SpringBobbinDto | SpringStripDto,
) -> tuple[str, Money, SpringKind, int | None, int]:
    """Maps a write DTO to repository arguments.

    :param dto: the dto.

    :return: name, price, kind, optional strip length, and diameter.
    """
    if isinstance(dto, SpringBobbinDto):
        return dto.name, _money(dto.price), SpringKind.BOBBIN, None, dto.diameter
    return dto.name, _money(dto.price), SpringKind.STRIP, dto.length, dto.diameter


def spring_replace_from_dto(
    spring_id: int,
    dto: SpringBobbinDto | SpringStripDto,
) -> BobbinSpring | StripSpring:
    """Builds a full spring value for replace.

    :param spring_id: id from the URL.
    :param dto: the dto.

    :return: ``BobbinSpring`` or ``StripSpring``.
    """
    name, price, kind, length, diameter = spring_from_write_dto(dto)
    sid = SpringID(spring_id)
    if kind is SpringKind.BOBBIN:
        return BobbinSpring(sid, name, price, diameter)
    assert length is not None
    return StripSpring(sid, name, price, length=length, diameter=diameter)


def sheet_to_read_dto(sheet: Sheet) -> SheetReadDto:
    """Handles sheet to read dto.

    :param sheet: the sheet.

    :return: the SheetReadDto result.
    """
    return SheetReadDto(
        id=sheet.id.value,
        paper=PaperDto(
            density=sheet.paper.density.value,
            thickness=sheet.paper.thickness,
            name=sheet.paper.type.value,
            price_per_kilo=str(sheet.paper.price_per_kilo.amount),
        ),
        format=format_to_dto(sheet.format),
    )


def sheet_from_write_dto(dto: SheetDto) -> tuple[Paper, Format]:
    """Handles sheet from write dto.

    :param dto: the dto.

    :return: the tuple[Paper, Format] result.
    """
    paper = Paper(
        density=PaperDensity(dto.paper.density),
        thickness=dto.paper.thickness,
        type=PaperType(dto.paper.name),
        price_per_kilo=_money(dto.paper.price_per_kilo),
    )
    return paper, format_from_dto(dto.format)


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


def staple_to_read_dto(staple: Staple) -> StapleReadDto:
    """Maps a staple to a read DTO."""
    return StapleReadDto(
        id=staple.id.value,
        name=staple.name,
        price=str(staple.price.amount),
    )


def staple_from_write_dto(dto: StapleWriteDto) -> tuple[str, Money]:
    """Parses staple write DTO."""
    return dto.name, _money(dto.price)


def staple_replace_from_dto(staple_id: int, dto: StapleWriteDto) -> Staple:
    """Builds staple for replace."""
    name, price = staple_from_write_dto(dto)
    return Staple(id=StapleID(staple_id), name=name, price=price)


def glue_to_read_dto(glue: Glue) -> GlueReadDto:
    """Maps glue to read DTO."""
    return GlueReadDto(
        id=glue.id.value,
        name=glue.name,
        price=str(glue.price.amount),
    )


def glue_from_write_dto(dto: GlueWriteDto) -> tuple[str, Money]:
    """Parses glue write DTO."""
    return dto.name, _money(dto.price)


def glue_replace_from_dto(glue_id: int, dto: GlueWriteDto) -> Glue:
    """Builds glue for replace."""
    name, price = glue_from_write_dto(dto)
    return Glue(id=GlueID(glue_id), name=name, price=price)


def staple_operator_from_dto(dto: OperatorDto) -> StapleOperator:
    """Parses staple operator DTO."""
    return StapleOperator(
        id=StapleOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def staple_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> StapleOperator:
    """Builds staple operator for replace."""
    parsed = staple_operator_from_dto(dto)
    return replace(parsed, id=StapleOperatorID(operator_id))


def glue_operator_from_dto(dto: OperatorDto) -> GlueOperator:
    """Parses glue operator DTO."""
    return GlueOperator(
        id=GlueOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def glue_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> GlueOperator:
    """Builds glue operator for replace."""
    parsed = glue_operator_from_dto(dto)
    return replace(parsed, id=GlueOperatorID(operator_id))


def spiral_operator_from_dto(dto: OperatorDto) -> SpiralOperator:
    """Parses spiral operator DTO."""
    return SpiralOperator(
        id=SpiralOperatorID(dto.id),
        name=dto.name,
        salary_by_operation=_money(dto.salary_by_operation),
    )


def spiral_operator_replace_from_dto(
    operator_id: int,
    dto: OperatorDto,
) -> SpiralOperator:
    """Builds spiral operator for replace."""
    parsed = spiral_operator_from_dto(dto)
    return replace(parsed, id=SpiralOperatorID(operator_id))
