"""add item favorites

Revision ID: 9c4a2d7e1b60
Revises: 35b3e73eac46
Create Date: 2026-12-29
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "9c4a2d7e1b60"
down_revision: Union[str, None] = "35b3e73eac46"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "items",
        sa.Column("is_favorite", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("items", "is_favorite")
