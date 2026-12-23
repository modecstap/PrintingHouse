"""Films."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["FilmRow"]

_MONEY = Numeric(18, 4)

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
