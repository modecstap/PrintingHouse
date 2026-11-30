"""Orders, blocks, and product additional work."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "OrderRow",
    "OrderBlockRow",
    "OrderAdditionalWorkRow",
]

_MONEY = Numeric(18, 4)

_BINDING_NULL = (
    "binding_type IS NULL AND binding_side IS NULL "
    "AND binding_salary IS NULL AND binding_spring_id IS NULL "
    "AND binding_staple_id IS NULL AND binding_staple_operator_id IS NULL "
    "AND binding_staple_binder_id IS NULL AND binding_staple_count IS NULL "
    "AND binding_glue_id IS NULL AND binding_glue_operator_id IS NULL "
    "AND binding_glue_binder_id IS NULL "
    "AND binding_spiral_operator_id IS NULL AND binding_spiral_binder_id IS NULL"
)

_BINDING_STAPLE = (
    "binding_type = 'STAPLE' AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_staple_id IS NOT NULL AND binding_staple_operator_id IS NOT NULL "
    "AND binding_staple_binder_id IS NOT NULL "
    "AND binding_staple_count IS NOT NULL AND binding_staple_count >= 1 "
    "AND binding_salary IS NULL AND binding_spring_id IS NULL "
    "AND binding_glue_id IS NULL AND binding_glue_operator_id IS NULL "
    "AND binding_glue_binder_id IS NULL "
    "AND binding_spiral_operator_id IS NULL AND binding_spiral_binder_id IS NULL"
)

_BINDING_GLUE = (
    "binding_type = 'GLUE' AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_glue_id IS NOT NULL AND binding_glue_operator_id IS NOT NULL "
    "AND binding_glue_binder_id IS NOT NULL "
    "AND binding_salary IS NULL AND binding_spring_id IS NULL "
    "AND binding_staple_id IS NULL AND binding_staple_operator_id IS NULL "
    "AND binding_staple_binder_id IS NULL AND binding_staple_count IS NULL "
    "AND binding_spiral_operator_id IS NULL AND binding_spiral_binder_id IS NULL"
)

_BINDING_SPIRAL = (
    "binding_type = 'SPIRAL' AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_spring_id IS NOT NULL "
    "AND binding_spiral_operator_id IS NOT NULL "
    "AND binding_spiral_binder_id IS NOT NULL "
    "AND binding_salary IS NULL "
    "AND binding_staple_id IS NULL AND binding_staple_operator_id IS NULL "
    "AND binding_staple_binder_id IS NULL AND binding_staple_count IS NULL "
    "AND binding_glue_id IS NULL AND binding_glue_operator_id IS NULL "
    "AND binding_glue_binder_id IS NULL"
)

_BINDING_HARDCOVER = (
    "binding_type = 'HARDCOVER' AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_salary IS NOT NULL "
    "AND binding_spring_id IS NULL "
    "AND binding_staple_id IS NULL AND binding_staple_operator_id IS NULL "
    "AND binding_staple_binder_id IS NULL AND binding_staple_count IS NULL "
    "AND binding_glue_id IS NULL AND binding_glue_operator_id IS NULL "
    "AND binding_glue_binder_id IS NULL "
    "AND binding_spiral_operator_id IS NULL AND binding_spiral_binder_id IS NULL"
)

_CK_ORDERS_BINDING = (
    f"({_BINDING_NULL}) OR ({_BINDING_STAPLE}) OR ({_BINDING_GLUE}) OR "
    f"({_BINDING_SPIRAL}) OR ({_BINDING_HARDCOVER})"
)


class OrderRow(Base):  # pylint: disable=too-few-public-methods
    """Order Row.
    """
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(_CK_ORDERS_BINDING, name="ck_orders_binding"),
    )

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
    binding_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    binding_side: Mapped[str | None] = mapped_column(Text, nullable=True)
    binding_salary: Mapped[Decimal | None] = mapped_column(_MONEY, nullable=True)
    binding_spring_id: Mapped[int | None] = mapped_column(
        ForeignKey("springs.id"),
        nullable=True,
    )
    binding_staple_id: Mapped[int | None] = mapped_column(
        ForeignKey("staples.id"),
        nullable=True,
    )
    binding_staple_operator_id: Mapped[int | None] = mapped_column(
        ForeignKey("staple_operators.id"),
        nullable=True,
    )
    binding_staple_binder_id: Mapped[int | None] = mapped_column(
        ForeignKey("staple_binders.id"),
        nullable=True,
    )
    binding_staple_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    binding_glue_id: Mapped[int | None] = mapped_column(
        ForeignKey("glues.id"),
        nullable=True,
    )
    binding_glue_operator_id: Mapped[int | None] = mapped_column(
        ForeignKey("glue_operators.id"),
        nullable=True,
    )
    binding_glue_binder_id: Mapped[int | None] = mapped_column(
        ForeignKey("glue_binders.id"),
        nullable=True,
    )
    binding_spiral_operator_id: Mapped[int | None] = mapped_column(
        ForeignKey("spiral_operators.id"),
        nullable=True,
    )
    binding_spiral_binder_id: Mapped[int | None] = mapped_column(
        ForeignKey("spiral_binders.id"),
        nullable=True,
    )


class OrderBlockRow(Base):  # pylint: disable=too-few-public-methods
    """Order Block Row.
    """
    __tablename__ = "order_blocks"

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"), unique=True)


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
