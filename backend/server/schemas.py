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
    "BaseMarkupsDto",
    "LoginRequest",
    "RegisterRequest",
    "TokenResponse",
    "CurrentUserRoleResponse",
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


class CoatingDto(BaseModel):
    """Coating Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str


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
    staple_id: int | None = None
    staple_operator_id: int | None = None
    staple_binder_id: int | None = None
    staple_count: int | None = None
    glue_id: int | None = None
    glue_operator_id: int | None = None
    glue_binder_id: int | None = None
    spring_id: int | None = None
    spiral_operator_id: int | None = None
    spiral_binder_id: int | None = None
    spring_count: int | None = None
    salary: str | None = None

    @model_validator(mode="after")
    def validate_binding_fields(self) -> Self:
        """Requires fields for the binding type and rejects unrelated keys."""
        if self.type == "STAPLE":
            for field in (
                "staple_id",
                "staple_operator_id",
                "staple_binder_id",
                "staple_count",
            ):
                if getattr(self, field) is None:
                    msg = f"для STAPLE нужен {field}"
                    raise ValueError(msg)
            if self.staple_count is not None and self.staple_count < 1:
                msg = "для STAPLE staple_count должен быть не меньше 1"
                raise ValueError(msg)
            for field in (
                "glue_id",
                "glue_operator_id",
                "glue_binder_id",
                "spring_id",
                "spiral_operator_id",
                "spiral_binder_id",
                "spring_count",
                "salary",
            ):
                if getattr(self, field) is not None:
                    msg = f"для STAPLE нельзя передавать {field}"
                    raise ValueError(msg)
            return self
        if self.type == "GLUE":
            for field in ("glue_id", "glue_operator_id", "glue_binder_id"):
                if getattr(self, field) is None:
                    msg = f"для GLUE нужен {field}"
                    raise ValueError(msg)
            for field in (
                "staple_id",
                "staple_operator_id",
                "staple_binder_id",
                "staple_count",
                "spring_id",
                "spiral_operator_id",
                "spiral_binder_id",
                "spring_count",
                "salary",
            ):
                if getattr(self, field) is not None:
                    msg = f"для GLUE нельзя передавать {field}"
                    raise ValueError(msg)
            return self
        if self.type == "SPIRAL":
            for field in (
                "spring_id",
                "spiral_operator_id",
                "spiral_binder_id",
                "spring_count",
            ):
                if getattr(self, field) is None:
                    msg = f"для SPIRAL нужен {field}"
                    raise ValueError(msg)
            if self.spring_count is not None and self.spring_count < 1:
                msg = "для SPIRAL spring_count должен быть не меньше 1"
                raise ValueError(msg)
            for field in (
                "staple_id",
                "staple_operator_id",
                "staple_binder_id",
                "staple_count",
                "glue_id",
                "glue_operator_id",
                "glue_binder_id",
                "salary",
            ):
                if getattr(self, field) is not None:
                    msg = f"для SPIRAL нельзя передавать {field}"
                    raise ValueError(msg)
            return self
        if self.salary is None:
            msg = "для HARDCOVER нужен salary"
            raise ValueError(msg)
        for field in (
            "staple_id",
            "staple_operator_id",
            "staple_binder_id",
            "staple_count",
            "glue_id",
            "glue_operator_id",
            "glue_binder_id",
            "spring_id",
            "spiral_operator_id",
            "spiral_binder_id",
            "spring_count",
        ):
            if getattr(self, field) is not None:
                msg = f"для HARDCOVER нельзя передавать {field}"
                raise ValueError(msg)
        return self

    @model_serializer(mode="wrap")
    def serialize_binding(self, serializer):
        """Drops keys that do not apply to this binding type."""
        data = serializer(self)
        if self.type == "STAPLE":
            keep = {"type", "side", "staple_id", "staple_operator_id",
                    "staple_binder_id", "staple_count"}
        elif self.type == "GLUE":
            keep = {"type", "side", "glue_id", "glue_operator_id", "glue_binder_id"}
        elif self.type == "SPIRAL":
            keep = {"type", "side", "spring_id", "spiral_operator_id",
                    "spiral_binder_id", "spring_count"}
        else:
            keep = {"type", "side", "salary"}
        return {key: value for key, value in data.items() if key in keep}


class ProductDto(BaseModel):
    """Product Dto.
    """
    model_config = ConfigDict(extra="ignore")

    parts_markup: int
    binding_markup: int = 0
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


class BaseMarkupsDto(BaseModel):
    """Company-wide default markup percents."""

    model_config = ConfigDict(extra="ignore")

    parts_markup: int
    binding_markup: int
    additional_work_markup: int


class LoginRequest(BaseModel):
    """Login Request.
    """
    username: str
    password: str


class RegisterRequest(BaseModel):
    """New user credentials."""

    username: str
    password: str


class TokenResponse(BaseModel):
    """Token Response.
    """
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class CurrentUserRoleResponse(BaseModel):
    """Current user's role from the database."""

    role: Literal["sales-manager", "engineer", "unassigned"]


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
    kind: Literal["ROLL", "PACKET"]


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
    kind: Literal["ROLL", "PACKET"]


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
