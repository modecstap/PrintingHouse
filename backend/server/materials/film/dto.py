"""Film catalog HTTP DTOs."""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field

from backend.server.coating.dto import CoatingDto
from backend.server.format.dto import FormatDto

__all__ = [
    "FilmRollDto",
    "FilmPacketDto",
    "FilmDto",
    "FilmReadDto",
]


class FilmRollDto(BaseModel):
    """Write payload for roll film."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["ROLL"]
    name: str
    price: str
    density: int
    coating: CoatingDto


class FilmPacketDto(BaseModel):
    """Write payload for packet film."""
    model_config = ConfigDict(extra="forbid")

    kind: Literal["PACKET"]
    name: str
    price: str
    density: int
    coating: CoatingDto
    format: FormatDto


FilmDto = Annotated[
    Union[FilmRollDto, FilmPacketDto],
    Field(discriminator="kind"),
]


class FilmReadDto(BaseModel):
    """Film Read Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    kind: Literal["ROLL", "PACKET"]
    price: str
    density: int
    coating: CoatingDto
    format: FormatDto | None = None