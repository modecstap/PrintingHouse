"""order binding_markup

Revision ID: d7e2a4f93b10
Revises: c4d6f1b82a09
Create Date: 2026-11-30 14:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "d7e2a4f93b10"
down_revision: Union[str, Sequence[str], None] = "c4d6f1b82a09"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "orders",
        sa.Column(
            "binding_markup",
            sa.Integer(),
            nullable=False,
            server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("orders", "binding_markup")