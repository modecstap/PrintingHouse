"""Chroma catalog JSON models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["ChromaDto"]


class ChromaDto(BaseModel):
    """Chroma Dto."""

    model_config = ConfigDict(extra="ignore")

    name: str
    cyan: int
    magenta: int
    yellow: int
    black: int