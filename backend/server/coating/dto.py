"""Coating catalog JSON models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["CoatingDto"]


class CoatingDto(BaseModel):
    """Coating Dto."""

    model_config = ConfigDict(extra="ignore")

    name: str