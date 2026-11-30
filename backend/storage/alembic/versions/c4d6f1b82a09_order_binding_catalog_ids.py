"""order binding catalog ids

Revision ID: c4d6f1b82a09
Revises: b2c4e8a91f07
Create Date: 2026-11-30 12:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from backend.storage.order.tables import _CK_ORDERS_BINDING

revision: str = "c4d6f1b82a09"
down_revision: Union[str, Sequence[str], None] = "b2c4e8a91f07"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_PREVIOUS_CHECK = (
    "(binding_type IS NULL AND binding_side IS NULL "
    "AND binding_material_price IS NULL AND binding_salary IS NULL "
    "AND binding_spring_id IS NULL) OR "
    "(binding_type IN ('STAPLE', 'GLUE', 'HARDCOVER') "
    "AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_salary IS NOT NULL "
    "AND binding_material_price IS NOT NULL "
    "AND binding_spring_id IS NULL) OR "
    "(binding_type = 'SPIRAL' "
    "AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_salary IS NOT NULL "
    "AND binding_spring_id IS NOT NULL "
    "AND binding_material_price IS NULL)"
)


def upgrade() -> None:
    op.execute(
        "UPDATE orders SET binding_type = NULL, binding_side = NULL, "
        "binding_material_price = NULL, binding_salary = NULL, "
        "binding_spring_id = NULL"
    )
    op.drop_constraint("fk_orders_binding_spring_id", "orders", type_="foreignkey")
    op.drop_constraint("ck_orders_binding", "orders", type_="check")
    op.drop_column("orders", "binding_material_price")
    op.add_column(
        "orders",
        sa.Column("binding_staple_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_staple_operator_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_staple_binder_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_staple_count", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_glue_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_glue_operator_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_glue_binder_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_spiral_operator_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_spiral_binder_id", sa.Integer(), nullable=True),
    )
    op.create_check_constraint("ck_orders_binding", "orders", _CK_ORDERS_BINDING)
    op.create_foreign_key(
        "fk_orders_binding_spring_id",
        "orders",
        "springs",
        ["binding_spring_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_staple_id",
        "orders",
        "staples",
        ["binding_staple_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_staple_operator_id",
        "orders",
        "staple_operators",
        ["binding_staple_operator_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_staple_binder_id",
        "orders",
        "staple_binders",
        ["binding_staple_binder_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_glue_id",
        "orders",
        "glues",
        ["binding_glue_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_glue_operator_id",
        "orders",
        "glue_operators",
        ["binding_glue_operator_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_glue_binder_id",
        "orders",
        "glue_binders",
        ["binding_glue_binder_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_spiral_operator_id",
        "orders",
        "spiral_operators",
        ["binding_spiral_operator_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_binding_spiral_binder_id",
        "orders",
        "spiral_binders",
        ["binding_spiral_binder_id"],
        ["id"],
    )


def downgrade() -> None:
    fks = (
        "fk_orders_binding_spiral_binder_id",
        "fk_orders_binding_spiral_operator_id",
        "fk_orders_binding_glue_binder_id",
        "fk_orders_binding_glue_operator_id",
        "fk_orders_binding_glue_id",
        "fk_orders_binding_staple_binder_id",
        "fk_orders_binding_staple_operator_id",
        "fk_orders_binding_staple_id",
        "fk_orders_binding_spring_id",
    )
    for name in fks:
        op.drop_constraint(name, "orders", type_="foreignkey")
    op.drop_constraint("ck_orders_binding", "orders", type_="check")
    for col in (
        "binding_spiral_binder_id",
        "binding_spiral_operator_id",
        "binding_glue_binder_id",
        "binding_glue_operator_id",
        "binding_glue_id",
        "binding_staple_count",
        "binding_staple_binder_id",
        "binding_staple_operator_id",
        "binding_staple_id",
    ):
        op.drop_column("orders", col)
    op.add_column(
        "orders",
        sa.Column("binding_material_price", sa.Numeric(18, 4), nullable=True),
    )
    op.create_check_constraint(
        "ck_orders_binding",
        "orders",
        _PREVIOUS_CHECK,
    )
    op.create_foreign_key(
        "fk_orders_binding_spring_id",
        "orders",
        "springs",
        ["binding_spring_id"],
        ["id"],
    )