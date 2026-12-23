"""Staple binder catalog JSON models."""

from pydantic import BaseModel, ConfigDict

__all__ = ["StapleBinderDto", "StapleBinderWriteDto"]


class StapleBinderDto(BaseModel):
    """Staple Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class StapleBinderWriteDto(BaseModel):
    """Staple Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str