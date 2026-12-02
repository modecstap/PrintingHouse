"""part_operations times column with backfill

Revision ID: a1c9e7f84d12
Revises: d7e2a4f93b10
Create Date: 2026-12-02 12:45:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.orm import Session

from backend.storage.alembic.part_operations_times_backfill import (
    backfill_part_operation_times,
)

revision: str = "a1c9e7f84d12"
down_revision: Union[str, Sequence[str], None] = "d7e2a4f93b10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "part_operations",
        sa.Column("times", sa.Integer(), nullable=True),
    )
    connection = op.get_bind()
    session = Session(bind=connection)
    try:
        backfill_part_operation_times(session)
        session.flush()
    finally:
        session.close()

    op.alter_column("part_operations", "times", nullable=False)
    op.create_check_constraint(
        "ck_part_operations_times",
        "part_operations",
        "times >= 1",
    )


def downgrade() -> None:
    op.drop_constraint("ck_part_operations_times", "part_operations")
    op.drop_column("part_operations", "times")