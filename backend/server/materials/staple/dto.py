"""Staple catalog HTTP DTOs."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["StapleWriteDto", "StapleReadDto"]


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