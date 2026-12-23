"""Cutter catalog JSON models."""

from pydantic import BaseModel, ConfigDict

__all__ = ["CutterDto", "CutterWriteDto"]


class CutterDto(BaseModel):
    """Cutter Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    max_stack: int


class CutterWriteDto(BaseModel):
    """Cutter Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    max_stack: int