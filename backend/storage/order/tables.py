"""Orders, product pages, binding subtypes, and additional work."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "OrderRow",
    "OrderPageRow",
    "OrderAdditionalWorkRow",
    "OrderStapleBindingRow",
    "OrderGlueBindingRow",
    "OrderSpiralBindingRow",
    "OrderHardcoverBindingRow",
]

_MONEY = Numeric(18, 4)

_BINDING_SIDE_CHECK = CheckConstraint(
    "side IN ('SHORT', 'LONG')",
    name="ck_order_bindings_side",
)


class OrderRow(Base):  # pylint: disable=too-few-public-methods
    """Order Row.
    """
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    parts_markup: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0")
    binding_markup: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0")
    description: Mapped[str] = mapped_column(
        Text, nullable=False, server_default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    next_print_run_id: Mapped[int] = mapped_column(Integer, nullable=False)


class OrderPageRow(Base):  # pylint: disable=too-few-public-methods
    """One product page specification on an order."""

    __tablename__ = "order_pages"
    __table_args__ = (
        CheckConstraint(
            "lamination IN ('DONT', 'ONE_ZERO', 'ONE_ONE')",
            name="ck_order_pages_lamination",
        ),
        CheckConstraint(
            "(lamination = 'DONT' AND film_id IS NULL) OR "
            "(lamination IN ('ONE_ZERO', 'ONE_ONE') AND film_id IS NOT NULL)",
            name="ck_order_pages_film_for_lamination",
        ),
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    format_id: Mapped[int] = mapped_column(ForeignKey("formats.id"))
    paper_type: Mapped[str] = mapped_column(Text)
    paper_density: Mapped[int] = mapped_column(Integer)
    chroma_id: Mapped[int] = mapped_column(ForeignKey("chroma.id"))
    lamination: Mapped[str] = mapped_column(Text)
    film_id: Mapped[int | None] = mapped_column(
        ForeignKey("films.id"),
        nullable=True,
    )
    die_cut: Mapped[bool] = mapped_column(Boolean)
    edges_id: Mapped[int] = mapped_column(ForeignKey("edges.id"))


class OrderAdditionalWorkRow(Base):  # pylint: disable=too-few-public-methods
    """Order Additional Work Row.
    """
    __tablename__ = "order_additional_works"

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    description: Mapped[str] = mapped_column(Text)
    markup: Mapped[int] = mapped_column(Integer)


class OrderStapleBindingRow(Base):  # pylint: disable=too-few-public-methods
    """Staple binding persisted for one order."""

    __tablename__ = "order_staple_bindings"
    __table_args__ = (
        _BINDING_SIDE_CHECK,
        CheckConstraint("staple_count >= 1", name="ck_order_staple_count"),
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    side: Mapped[str] = mapped_column(Text, nullable=False)
    staple_id: Mapped[int] = mapped_column(ForeignKey("staples.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("staple_operators.id"))
    binder_id: Mapped[int] = mapped_column(ForeignKey("staple_binders.id"))
    staple_count: Mapped[int] = mapped_column(Integer)


class OrderGlueBindingRow(Base):  # pylint: disable=too-few-public-methods
    """Glue binding persisted for one order."""

    __tablename__ = "order_glue_bindings"
    __table_args__ = (_BINDING_SIDE_CHECK,)

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    side: Mapped[str] = mapped_column(Text, nullable=False)
    glue_id: Mapped[int] = mapped_column(ForeignKey("glues.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("glue_operators.id"))
    binder_id: Mapped[int] = mapped_column(ForeignKey("glue_binders.id"))


class OrderSpiralBindingRow(Base):  # pylint: disable=too-few-public-methods
    """Spiral binding persisted for one order."""

    __tablename__ = "order_spiral_bindings"
    __table_args__ = (
        _BINDING_SIDE_CHECK,
        CheckConstraint("spring_count >= 1", name="ck_order_spiral_spring_count"),
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    side: Mapped[str] = mapped_column(Text, nullable=False)
    spring_id: Mapped[int] = mapped_column(ForeignKey("springs.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("spiral_operators.id"))
    binder_id: Mapped[int] = mapped_column(ForeignKey("spiral_binders.id"))
    spring_count: Mapped[int] = mapped_column(Integer)


class OrderHardcoverBindingRow(Base):  # pylint: disable=too-few-public-methods
    """Hardcover binding persisted for one order."""

    __tablename__ = "order_hardcover_bindings"
    __table_args__ = (_BINDING_SIDE_CHECK,)

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    side: Mapped[str] = mapped_column(Text, nullable=False)
    salary: Mapped[Decimal] = mapped_column(_MONEY)