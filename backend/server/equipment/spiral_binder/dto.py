"""Spiral binder catalog JSON models."""

from pydantic import BaseModel, ConfigDict

__all__ = ["SpiralBinderDto", "SpiralBinderWriteDto"]


class SpiralBinderDto(BaseModel):
    """Spiral Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class SpiralBinderWriteDto(BaseModel):
    """Spiral Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str