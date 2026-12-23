"""Laminate operation JSON model."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["LaminateOpDto"]


class LaminateOpDto(BaseModel):
    """Laminate Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    laminator_id: int
    operator_id: int