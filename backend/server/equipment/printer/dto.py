"""Printer catalog JSON models."""

from pydantic import BaseModel, ConfigDict

__all__ = ["PrinterDto", "PrinterWriteDto"]


class PrinterDto(BaseModel):
    """Printer Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    startup: str
    cyan: str
    magenta: str
    yellow: str
    black: str


class PrinterWriteDto(BaseModel):
    """Printer Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    startup: str
    cyan: str
    magenta: str
    yellow: str
    black: str