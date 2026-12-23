"""Spring catalog HTTP DTOs."""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "SpringBobbinDto",
    "SpringStripDto",
    "SpringDto",
    "SpringReadDto",
]


class SpringBobbinDto(BaseModel):
    """Write payload for a bobbin spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["BOBBIN"]
    name: str
    price: str
    diameter: int


class SpringStripDto(BaseModel):
    """Write payload for a strip spring."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["STRIP"]
    name: str
    price: str
    length: int
    diameter: int


SpringDto = Annotated[
    Union[SpringBobbinDto, SpringStripDto],
    Field(discriminator="kind"),
]


class SpringReadDto(BaseModel):
    """Spring Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    kind: Literal["BOBBIN", "STRIP"]
    price: str
    diameter: int
    length: int | None = None