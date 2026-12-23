"""JSON request and response models."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self, Union

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_serializer,
    model_validator,
)

from backend.server.base_markup.dto import BaseMarkupsDto
from backend.server.chroma.dto import ChromaDto
from backend.server.coating.dto import CoatingDto
from backend.server.edges.dto import EdgesDto
from backend.server.equipment.cutter.dto import CutterDto, CutterWriteDto
from backend.server.equipment.glue_binder.dto import GlueBinderDto, GlueBinderWriteDto
from backend.server.equipment.laminator.dto import LaminatorDto, LaminatorWriteDto
from backend.server.equipment.printer.dto import PrinterDto, PrinterWriteDto
from backend.server.equipment.spiral_binder.dto import SpiralBinderDto, SpiralBinderWriteDto
from backend.server.equipment.staple_binder.dto import StapleBinderDto, StapleBinderWriteDto
from backend.server.format.dto import FormatDto
from backend.server.materials.dto import PaperDto
from backend.server.materials.film.dto import (
    FilmDto,
    FilmPacketDto,
    FilmReadDto,
    FilmRollDto,
)
from backend.server.materials.glue.dto import GlueReadDto, GlueWriteDto
from backend.server.materials.sheet.dto import SheetDto, SheetReadDto
from backend.server.materials.spring.dto import (
    SpringBobbinDto,
    SpringDto,
    SpringReadDto,
    SpringStripDto,
)
from backend.server.materials.staple.dto import StapleReadDto, StapleWriteDto
from backend.server.operations.cut.dto import CutOpDto
from backend.server.operations.die_cut.dto import DieCutOpDto
from backend.server.operations.laminate.dto import LaminateOpDto
from backend.server.operations.print.dto import PrintOpDto
from backend.server.personal.dto import OperatorDto, OperatorWriteDto
from backend.server.product.dto import (
    AdditionalWorkDto,
    BindingDto,
    PageDto,
    PageSpecificationDto,
    ProductDto,
)


__all__ = [
    "FormatDto",
    "CoatingDto",
    "PaperDto",
    "SheetDto",
    "EdgesDto",
    "ChromaDto",
    "PageSpecificationDto",
    "PrintOpDto",
    "FilmRollDto",
    "FilmPacketDto",
    "FilmDto",
    "FilmReadDto",
    "SpringBobbinDto",
    "SpringStripDto",
    "SpringDto",
    "SpringReadDto",
    "SheetReadDto",
    "LaminateOpDto",
    "CutOpDto",
    "DieCutOpDto",
    "PageDto",
    "AdditionalWorkDto",
    "BindingDto",
    "ProductDto",
    "OrderWriteDto",
    "OrderDto",
    "OrderReportDto",
    "SaveOrderResponseDto",
    "ReferenceDto",
    "BaseMarkupsDto",
    "PrinterDto",
    "LaminatorDto",
    "CutterDto",
    "OperatorDto",
    "PrinterWriteDto",
    "LaminatorWriteDto",
    "CutterWriteDto",
    "OperatorWriteDto",
    "StapleWriteDto",
    "StapleReadDto",
    "GlueWriteDto",
    "GlueReadDto",
    "StapleBinderDto",
    "StapleBinderWriteDto",
    "GlueBinderDto",
    "GlueBinderWriteDto",
    "SpiralBinderDto",
    "SpiralBinderWriteDto",
]


class FilmRollDto(BaseModel):
    """Write payload for roll film."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["ROLL"]
    name: str
    price: str
    density: int
    coating: CoatingDto


class FilmPacketDto(BaseModel):
    """Write payload for packet film."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["PACKET"]
    name: str
    price: str
    density: int
    coating: CoatingDto
    format: FormatDto


FilmDto = Annotated[
    Union[FilmRollDto, FilmPacketDto],
    Field(discriminator="kind"),
]


class FilmReadDto(BaseModel):
    """Film Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    kind: Literal["ROLL", "PACKET"]
    price: str
    density: int
    coating: CoatingDto
    format: FormatDto | None = None


class StapleWriteDto(BaseModel):
    """Staple Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    price: str


class StapleReadDto(BaseModel):
    """Staple Read Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    price: str


class GlueWriteDto(BaseModel):
    """Glue Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    price: str


class GlueReadDto(BaseModel):
    """Glue Read Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    price: str


class SpringBobbinDto(BaseModel):
    """Write payload for a bobbin spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["BOBBIN"]
    name: str
    price: str
    diameter: int


class SpringStripDto(BaseModel):
    """Write payload for a strip spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["STRIP"]
    name: str
    price: str
    length: int
    diameter: int


SpringDto = Annotated[
    Union[SpringBobbinDto, SpringStripDto],
    Field(discriminator="kind"),
]


class SpringReadDto(BaseModel):
    """Spring Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    kind: Literal["BOBBIN", "STRIP"]
    price: str
    diameter: int
    length: int | None = None


class SheetReadDto(BaseModel):
    """Sheet Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    paper: PaperDto
    format: FormatDto


class OrderWriteDto(BaseModel):
    """Order Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    product: ProductDto
    count: int
    description: str = ""


class OrderDto(BaseModel):
    """Order Dto.
    """
    id: int
    count: int
    description: str
    created_at: datetime
    product: ProductDto


class OrderReportDto(BaseModel):
    """Order Report Dto.
    """
    product_price: str
    order_price: str
    income: str
    impositions: tuple[int, ...]


class SaveOrderResponseDto(BaseModel):
    """Save Order Response Dto.
    """
    id: int


class ReferenceDto(BaseModel):
    """Reference Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    description: str
    order_id: int
