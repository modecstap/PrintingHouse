"""Edges catalog JSON models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["EdgesDto"]


class EdgesDto(BaseModel):
    """Edges Dto."""

    model_config = ConfigDict(extra="ignore")

    name: str
    bleeds: int
    spacing: int