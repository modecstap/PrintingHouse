"""Reference HTTP DTOs."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["ReferenceDto"]


class ReferenceDto(BaseModel):
    """Reference Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    description: str
    order_id: int