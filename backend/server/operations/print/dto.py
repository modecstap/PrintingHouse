"""Print operation JSON model."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["PrintOpDto"]


class PrintOpDto(BaseModel):
    """Print Op Dto.
    """
    model_config = ConfigDict(extra="forbid")

    printer_id: int
    operator_id: int