"""Glue binder catalog JSON models."""

from pydantic import BaseModel, ConfigDict

__all__ = ["GlueBinderDto", "GlueBinderWriteDto"]


class GlueBinderDto(BaseModel):
    """Glue Binder Dto."""
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str


class GlueBinderWriteDto(BaseModel):
    """Glue Binder Write Dto."""
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str