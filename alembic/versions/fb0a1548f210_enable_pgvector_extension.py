"""enable pgvector extension

Revision ID: fb0a1548f210
Revises: 40dc096ce8f7
Create Date: 2026-12-28 18:22:07.600158

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fb0a1548f210'
down_revision: Union[str, Sequence[str], None] = '40dc096ce8f7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")
