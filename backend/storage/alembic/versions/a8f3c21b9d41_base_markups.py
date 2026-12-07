"""base_markups

Revision ID: a8f3c21b9d41
Revises: b7e4d91a3c20
Create Date: 2026-12-07 19:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a8f3c21b9d41"
down_revision: Union[str, Sequence[str], None] = "b7e4d91a3c20"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "base_markups",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("parts_markup", sa.Integer(), nullable=False),
        sa.Column("binding_markup", sa.Integer(), nullable=False),
        sa.Column("additional_work_markup", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("base_markups")