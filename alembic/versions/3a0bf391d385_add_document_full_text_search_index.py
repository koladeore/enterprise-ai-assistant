"""add document full text search index

Revision ID: 3a0bf391d385
Revises: 841ae4af3f65
Create Date: 2026-12-30 12:54:13.238070

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a0bf391d385'
down_revision: Union[str, Sequence[str], None] = '841ae4af3f65'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE INDEX ix_document_chunks_fulltext
        ON document_chunks
        USING GIN (
            to_tsvector('english', content)
        )
    """)


def downgrade() -> None:
    op.execute("""
        DROP INDEX IF EXISTS
        ix_document_chunks_fulltext
    """)
