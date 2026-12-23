"""Press sheets."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["SheetRow"]

_MONEY = Numeric(18, 4)
_THICKNESS_MM = Numeric(6, 2)

class SheetRow(Base):  # pylint: disable=too-few-public-methods
    """Sheet Row.
    """
    __tablename__ = "sheets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_density: Mapped[int] = mapped_column(Integer)
    paper_thickness: Mapped[Decimal] = mapped_column(_THICKNESS_MM)
    paper_type: Mapped[str] = mapped_column(Text)
    paper_price_per_kilo: Mapped[Decimal] = mapped_column(_MONEY)
    format_id: Mapped[int] = mapped_column(ForeignKey("formats.id"))
