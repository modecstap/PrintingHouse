"""Format catalog JSON models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["FormatDto"]


class FormatDto(BaseModel):
    """Format Dto."""

    model_config = ConfigDict(extra="ignore")

    name: str
    height: int
    width: int