"""Singleton company-wide base markup row."""

from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["BaseMarkupRow"]


class BaseMarkupRow(Base):  # pylint: disable=too-few-public-methods
    """At most one row (``id`` always ``1``) with default markup percents."""

    __tablename__ = "base_markups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parts_markup: Mapped[int] = mapped_column(Integer, nullable=False)
    binding_markup: Mapped[int] = mapped_column(Integer, nullable=False)
    additional_work_markup: Mapped[int] = mapped_column(
        Integer, nullable=False
    )