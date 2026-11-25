"""Films and press sheets."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Identity, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "FilmRow",
    "SheetRow",
    "SpringRow",
]

_MONEY = Numeric(18, 4)
_THICKNESS_MM = Numeric(6, 2)


class FilmRow(Base):  # pylint: disable=too-few-public-methods
    """Film Row.
    """
    __tablename__ = "films"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    density: Mapped[int] = mapped_column(Integer)


class SpringRow(Base):  # pylint: disable=too-few-public-methods
    """Spring catalog row (bobbin or strip)."""

    __tablename__ = "springs"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('BOBBIN', 'STRIP')",
            name="ck_springs_kind",
        ),
        CheckConstraint(
            "(kind = 'BOBBIN' AND length IS NULL) OR "
            "(kind = 'STRIP' AND length IS NOT NULL AND length > 0)",
            name="ck_springs_length",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    kind: Mapped[str] = mapped_column(Text)
    length: Mapped[int | None] = mapped_column(Integer, nullable=True)


class SheetRow(Base):  # pylint: disable=too-few-public-methods
    """Sheet Row.
    """
    __tablename__ = "sheets"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    paper_density: Mapped[int] = mapped_column(Integer)
    paper_thickness: Mapped[Decimal] = mapped_column(_THICKNESS_MM)
    paper_name: Mapped[str] = mapped_column(Text)
    paper_price_per_kilo: Mapped[Decimal] = mapped_column(_MONEY)
    format_name: Mapped[str] = mapped_column(Text)
    format_height: Mapped[int] = mapped_column(Integer)
    format_width: Mapped[int] = mapped_column(Integer)
