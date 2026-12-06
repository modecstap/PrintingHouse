"""Printers, laminators, and cutters."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "PrinterRow",
    "LaminatorRow",
    "CutterRow",
    "StapleBinderRow",
    "GlueBinderRow",
    "SpiralBinderRow",
]

_MONEY = Numeric(18, 4)


class PrinterRow(Base):  # pylint: disable=too-few-public-methods
    """Printer Row.
    """
    __tablename__ = "printers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
    cyan: Mapped[Decimal] = mapped_column(_MONEY)
    magenta: Mapped[Decimal] = mapped_column(_MONEY)
    yellow: Mapped[Decimal] = mapped_column(_MONEY)
    black: Mapped[Decimal] = mapped_column(_MONEY)


class LaminatorRow(Base):  # pylint: disable=too-few-public-methods
    """Laminator Row.
    """
    __tablename__ = "laminators"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('ROLL', 'PACKET')",
            name="ck_laminators_kind",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
    kind: Mapped[str] = mapped_column(Text)


class StapleBinderRow(Base):  # pylint: disable=too-few-public-methods
    """Staple binder Row."""

    __tablename__ = "staple_binders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)


class GlueBinderRow(Base):  # pylint: disable=too-few-public-methods
    """Glue binder Row."""

    __tablename__ = "glue_binders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)


class SpiralBinderRow(Base):  # pylint: disable=too-few-public-methods
    """Spiral binder Row."""

    __tablename__ = "spiral_binders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)


class CutterRow(Base):  # pylint: disable=too-few-public-methods
    """Cutter Row.
    """
    __tablename__ = "cutters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    max_stack: Mapped[int] = mapped_column(Integer)
