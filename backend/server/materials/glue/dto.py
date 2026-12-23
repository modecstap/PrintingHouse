"""Glue catalog HTTP DTOs."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["GlueWriteDto", "GlueReadDto"]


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