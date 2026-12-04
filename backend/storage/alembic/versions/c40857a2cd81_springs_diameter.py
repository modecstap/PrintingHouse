"""springs_diameter

Revision ID: c40857a2cd81
Revises: e9f1a2b83c14
Create Date: 2026-12-04 19:35:12.607180

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c40857a2cd81"
down_revision: Union[str, Sequence[str], None] = "e9f1a2b83c14"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "springs",
        sa.Column("diameter", sa.Integer(), nullable=True),
    )
    op.execute(sa.text("UPDATE springs SET diameter = 9 WHERE diameter IS NULL"))
    op.alter_column(
        "springs",
        "diameter",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_check_constraint(
        "ck_springs_diameter",
        "springs",
        "diameter > 0",
    )


def downgrade() -> None:
    op.drop_constraint("ck_springs_diameter", "springs", type_="check")
    op.drop_column("springs", "diameter")