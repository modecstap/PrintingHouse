"""order_spiral_spring_count

Revision ID: b3611a74a4fe
Revises: a8f3c21b9d41
Create Date: 2026-12-07 20:02:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b3611a74a4fe"
down_revision: Union[str, Sequence[str], None] = "a8f3c21b9d41"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "order_spiral_bindings",
        sa.Column("spring_count", sa.Integer(), nullable=True),
    )
    op.execute(
        sa.text(
            "UPDATE order_spiral_bindings SET spring_count = 1"
            " WHERE spring_count IS NULL",
        ),
    )
    op.alter_column(
        "order_spiral_bindings",
        "spring_count",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_check_constraint(
        "ck_order_spiral_spring_count",
        "order_spiral_bindings",
        "spring_count >= 1",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_order_spiral_spring_count",
        "order_spiral_bindings",
        type_="check",
    )
    op.drop_column("order_spiral_bindings", "spring_count")