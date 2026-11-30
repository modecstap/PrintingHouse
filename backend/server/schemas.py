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


__all__ = [
    "FormatDto",
    "PaperDto",
    "SheetDto",
    "EdgesDto",
    "ChromaDto",
    "PageSpecificationDto",
    "PrintOpDto",
    "FilmDto",
    "FilmReadDto",
    "SpringBobbinDto",
    "SpringStripDto",
    "SpringDto",
    "SpringReadDto",
    "SheetReadDto",
    "CreatedIdDto",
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
    "LoginRequest",
    "TokenResponse",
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

class FormatDto(BaseModel):
    """Format Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    height: int
    width: int


class PaperDto(BaseModel):
    """Paper Dto.
    """
    model_config = ConfigDict(extra="ignore")

    density: int
    thickness: Decimal
    name: str
    price_per_kilo: str

    @field_validator("thickness")
    @classmethod
    def validate_thickness(cls, value: Decimal) -> Decimal:
        """Validates thickness.

        :param value: the value.

        :raises ValueError: when the operation fails.

        :return: the Decimal result.
        """
        if value <= 0:
            msg = f"толщина бумаги меньше или равна 0, толщина={value} мм"
            raise ValueError(msg)
        if value != value.quantize(Decimal("0.01")):
            msg = (
                f"толщина бумаги имеет более 2 знаков после запятой, "
                f"толщина={value} мм"
            )
            raise ValueError(msg)
        return value


class SheetDto(BaseModel):
    """Sheet Dto.
    """
    model_config = ConfigDict(extra="ignore")

    paper: PaperDto
    format: FormatDto


class EdgesDto(BaseModel):
    """Edges Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    bleeds: int
    spacing: int


class ChromaDto(BaseModel):
    """Chroma Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    cyan: int
    magenta: int
    yellow: int
    black: int


class PrintOpDto(BaseModel):
    """Print Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    printer_id: int
    operator_id: int


class FilmDto(BaseModel):
    """Film Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    price: str
    density: int


class FilmReadDto(BaseModel):
    """Film Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    price: str
    density: int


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


class StapleBinderDto(BaseModel):
    """Staple Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class StapleBinderWriteDto(BaseModel):
    """Staple Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str


class GlueBinderDto(BaseModel):
    """Glue Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class GlueBinderWriteDto(BaseModel):
    """Glue Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str


class SpiralBinderDto(BaseModel):
    """Spiral Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class SpiralBinderWriteDto(BaseModel):
    """Spiral Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str


class SpringBobbinDto(BaseModel):
    """Write payload for a bobbin spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["BOBBIN"]
    name: str
    price: str


class SpringStripDto(BaseModel):
    """Write payload for a strip spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["STRIP"]
    name: str
    price: str
    length: int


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
    length: int | None = None


class SheetReadDto(BaseModel):
    """Sheet Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    paper: PaperDto
    format: FormatDto


class CreatedIdDto(BaseModel):
    """Created Id Dto.
    """
    id: int


class LaminateOpDto(BaseModel):
    """Laminate Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    laminator_id: int
    operator_id: int


class CutOpDto(BaseModel):
    """Cut Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    cutter_id: int
    operator_id: int


class DieCutOpDto(BaseModel):
    """Die Cut Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    operator_id: int


class PageSpecificationDto(BaseModel):
    """Page Specification Dto.
    """
    model_config = ConfigDict(extra="ignore")

    target: FormatDto
    paper_type: str
    paper_density: int
    chroma: ChromaDto
    lamination: Literal["DONT", "ONE_ZERO", "ONE_ONE"]
    film_id: int | None = None
    die_cut: bool
    edges: EdgesDto


class PageDto(BaseModel):
    """One product page in a write or read payload.
    """
    model_config = ConfigDict(extra="forbid")

    specification: PageSpecificationDto
    count: int
    press_sheet: SheetReadDto
    print: PrintOpDto
    laminate: LaminateOpDto | None
    die_cut: DieCutOpDto | None
    cut: CutOpDto | None


class AdditionalWorkDto(BaseModel):
    """Additional Work Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    price: str
    description: str
    markup: int


class BindingDto(BaseModel):
    """Product binding in a write or read payload."""
    model_config = ConfigDict(extra="ignore")

    type: Literal["STAPLE", "GLUE", "SPIRAL", "HARDCOVER"]
    side: Literal["SHORT", "LONG"]
    salary: str
    material_price: str | None = None
    spring_id: int | None = None

    @model_validator(mode="after")
    def validate_price_fields(self) -> Self:
        """Rejects SPIRAL without ``spring_id`` or priced types without material."""
        if self.type == "SPIRAL":
            if self.spring_id is None:
                msg = "для SPIRAL нужен spring_id"
                raise ValueError(msg)
            if self.material_price is not None:
                msg = "для SPIRAL нельзя передавать material_price"
                raise ValueError(msg)
            return self
        if self.material_price is None:
            msg = f"для {self.type} нужен material_price"
            raise ValueError(msg)
        if self.spring_id is not None:
            msg = f"для {self.type} нельзя передавать spring_id"
            raise ValueError(msg)
        return self

    @model_serializer(mode="wrap")
    def serialize_binding(self, serializer):
        """Omits ``material_price`` for spiral and ``spring_id`` for priced types."""
        data = serializer(self)
        if self.type == "SPIRAL":
            data.pop("material_price", None)
        else:
            data.pop("spring_id", None)
        return data


class ProductDto(BaseModel):
    """Product Dto.
    """
    model_config = ConfigDict(extra="ignore")

    parts_markup: int
    blocks: tuple[PageDto, ...]
    operations: tuple[AdditionalWorkDto, ...] = ()
    binding: BindingDto | None = None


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


class LoginRequest(BaseModel):
    """Login Request.
    """
    username: str
    password: str


class TokenResponse(BaseModel):
    """Token Response.
    """
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class PrinterDto(BaseModel):
    """Printer Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str
    cyan: str
    magenta: str
    yellow: str
    black: str


class LaminatorDto(BaseModel):
    """Laminator Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class CutterDto(BaseModel):
    """Cutter Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    max_stack: int


class OperatorDto(BaseModel):
    """Operator Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    salary_by_operation: str


class PrinterWriteDto(BaseModel):
    """Printer Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str
    cyan: str
    magenta: str
    yellow: str
    black: str


class LaminatorWriteDto(BaseModel):
    """Laminator Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str


class CutterWriteDto(BaseModel):
    """Cutter Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    max_stack: int


class OperatorWriteDto(BaseModel):
    """Operator Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    salary_by_operation: str
