"""Base markups JSON models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["BaseMarkupsDto"]


class BaseMarkupsDto(BaseModel):
    """Company-wide default markup percents."""

    model_config = ConfigDict(extra="ignore")

    parts_markup: int
    binding_markup: int
    additional_work_markup: int