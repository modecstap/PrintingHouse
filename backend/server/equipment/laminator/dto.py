"""Laminator catalog JSON models."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

__all__ = ["LaminatorDto", "LaminatorWriteDto"]


class LaminatorDto(BaseModel):
    """Laminator Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str
    kind: Literal["ROLL", "PACKET"]


class LaminatorWriteDto(BaseModel):
    """Laminator Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str
    kind: Literal["ROLL", "PACKET"]