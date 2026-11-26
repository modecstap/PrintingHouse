"""Formats catalog rows."""

from sqlalchemy import Identity, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "FormatRow",
]


class FormatRow(Base):  # pylint: disable=too-few-public-methods
    """Format catalog row."""

    __tablename__ = "formats"
    __table_args__ = (
        UniqueConstraint(
            "name",
            "height",
            "width",
            name="uq_formats_name_height_width",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    height: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)