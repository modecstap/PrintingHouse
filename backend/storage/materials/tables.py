"""Films and press sheets."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "FilmRow",
    "SheetRow",
    "SpringRow",
    "StapleRow",
    "GlueRow",
]

_MONEY = Numeric(18, 4)
_THICKNESS_MM = Numeric(6, 2)


class FilmRow(Base):  # pylint: disable=too-few-public-methods
    """Film Row.
    """
    __tablename__ = "films"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('ROLL', 'PACKET')",
            name="ck_films_kind",
        ),
        CheckConstraint(
            "(kind = 'ROLL' AND format_name IS NULL AND format_width IS NULL "
            "AND format_height IS NULL) OR "
            "(kind = 'PACKET' AND format_name IS NOT NULL "
            "AND format_width IS NOT NULL AND format_height IS NOT NULL "
            "AND format_width > 0 AND format_height > 0)",
            name="ck_films_format",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    density: Mapped[int] = mapped_column(Integer)
    coating_id: Mapped[int] = mapped_column(ForeignKey("coatings.id"))
    kind: Mapped[str] = mapped_column(Text)
    format_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    format_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    format_height: Mapped[int | None] = mapped_column(Integer, nullable=True)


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
        CheckConstraint(
            "diameter > 0",
            name="ck_springs_diameter",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    kind: Mapped[str] = mapped_column(Text)
    length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diameter: Mapped[int] = mapped_column(Integer)


class StapleRow(Base):  # pylint: disable=too-few-public-methods
    """Staple Row."""

    __tablename__ = "staples"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)


class GlueRow(Base):  # pylint: disable=too-few-public-methods
    """Glue Row."""

    __tablename__ = "glues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)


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