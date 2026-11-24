"""order row binding columns

Revision ID: c3b7d2e84f11
Revises: b7e2c4a91d08
Create Date: 2026-11-25 12:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "c3b7d2e84f11"
down_revision: Union[str, Sequence[str], None] = "b7e2c4a91d08"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_BINDING_CHECK = (
    "(binding_type IS NULL AND binding_side IS NULL "
    "AND binding_material_price IS NULL AND binding_salary IS NULL) OR "
    "(binding_type IN ('STAPLE', 'GLUE', 'SPIRAL', 'HARDCOVER') "
    "AND binding_side IN ('SHORT', 'LONG') "
    "AND binding_material_price IS NOT NULL "
    "AND binding_salary IS NOT NULL)"
)


def upgrade() -> None:
    op.add_column("orders", sa.Column("binding_type", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("binding_side", sa.Text(), nullable=True))
    op.add_column(
        "orders",
        sa.Column("binding_material_price", sa.Numeric(18, 4), nullable=True),
    )
    op.add_column(
        "orders",
        sa.Column("binding_salary", sa.Numeric(18, 4), nullable=True),
    )
    op.create_check_constraint("ck_orders_binding", "orders", _BINDING_CHECK)


def downgrade() -> None:
    op.drop_constraint("ck_orders_binding", "orders", type_="check")
    op.drop_column("orders", "binding_salary")
    op.drop_column("orders", "binding_material_price")
    op.drop_column("orders", "binding_side")
    op.drop_column("orders", "binding_type")