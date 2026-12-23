"""Cut operation JSON model."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["CutOpDto"]


class CutOpDto(BaseModel):
    """Cut Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    cutter_id: int
    operator_id: int