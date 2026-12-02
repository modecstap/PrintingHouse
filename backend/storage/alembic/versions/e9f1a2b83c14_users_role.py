"""users_role

Revision ID: e9f1a2b83c14
Revises: 6056952124e4
Create Date: 2026-12-02 14:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e9f1a2b83c14"
down_revision: Union[str, Sequence[str], None] = "6056952124e4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("role", sa.Text(), nullable=False, server_default="engineer"),
    )


def downgrade() -> None:
    op.drop_column("users", "role")