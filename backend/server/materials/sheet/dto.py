"""Sheet catalog HTTP DTOs."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from backend.server.format.dto import FormatDto
from backend.server.materials.dto import PaperDto

__all__ = ["SheetDto", "SheetReadDto"]


class SheetDto(BaseModel):
    """Sheet Dto.
    """
    model_config = ConfigDict(extra="ignore")

    paper: PaperDto
    format: FormatDto


class SheetReadDto(BaseModel):
    """Sheet Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    paper: PaperDto
    format: FormatDto