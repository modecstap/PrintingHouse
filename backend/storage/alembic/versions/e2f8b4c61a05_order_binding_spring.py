"""order row binding_spring_id and spiral check

Revision ID: e2f8b4c61a05
Revises: d5a1c3e92f04
Create Date: 2026-11-25 15:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "e2f8b4c61a05"
down_revision: Union[str, Sequence[str], None] = "d5a1c3e92f04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_BINDING_CHECK = (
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
    op.add_column(
        "orders",
        sa.Column("binding_spring_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "fk_orders_binding_spring_id",
        "orders",
        "springs",
        ["binding_spring_id"],
        ["id"],
    )
    op.drop_constraint("ck_orders_binding", "orders", type_="check")
    op.create_check_constraint("ck_orders_binding", "orders", _BINDING_CHECK)


def downgrade() -> None:
    op.drop_constraint("ck_orders_binding", "orders", type_="check")
    op.drop_constraint("fk_orders_binding_spring_id", "orders", type_="foreignkey")
    op.drop_column("orders", "binding_spring_id")
    op.create_check_constraint(
        "ck_orders_binding",
        "orders",
        (
            "(binding_type IS NULL AND binding_side IS NULL "
            "AND binding_material_price IS NULL AND binding_salary IS NULL) OR "
            "(binding_type IN ('STAPLE', 'GLUE', 'SPIRAL', 'HARDCOVER') "
            "AND binding_side IN ('SHORT', 'LONG') "
            "AND binding_material_price IS NOT NULL "
            "AND binding_salary IS NOT NULL)"
        ),
    )