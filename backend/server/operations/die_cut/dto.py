"""Die cut operation JSON model."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["DieCutOpDto"]


class DieCutOpDto(BaseModel):
    """Die Cut Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    operator_id: int