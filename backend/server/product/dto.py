"""Product and page JSON models."""

from __future__ import annotations

from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_serializer, model_validator

from backend.server.chroma.dto import ChromaDto
from backend.server.edges.dto import EdgesDto
from backend.server.format.dto import FormatDto
from backend.server.materials.sheet.dto import SheetReadDto
from backend.server.operations.cut.dto import CutOpDto
from backend.server.operations.die_cut.dto import DieCutOpDto
from backend.server.operations.laminate.dto import LaminateOpDto
from backend.server.operations.print.dto import PrintOpDto

__all__ = [
    "PageSpecificationDto",
    "PageDto",
    "AdditionalWorkDto",
    "BindingDto",
    "ProductDto",
]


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