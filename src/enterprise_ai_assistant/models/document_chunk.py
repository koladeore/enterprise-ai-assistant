import uuid

from sqlalchemy import (
    BigInteger,
    Integer,
    Text,
    ForeignKey,
    Uuid,
    UniqueConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector

from enterprise_ai_assistant.db.base import Base


class DocumentChunk(Base):

    __tablename__ = "document_chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_document_chunk_index"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    document_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "documents.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    page_number: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    embedding: Mapped[list[float]] = mapped_column(
        Vector(768),
        nullable=False
    )