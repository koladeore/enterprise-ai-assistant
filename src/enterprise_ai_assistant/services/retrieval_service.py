from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.models.document import Document

from enterprise_ai_assistant.models.document_chunk import (
    DocumentChunk
)

from enterprise_ai_assistant.providers.embeddings import (
    get_embedding_model
)

from enterprise_ai_assistant.schemas.rag import (
    RetrievedChunk
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError
)


class RetrievalService:

    def __init__(self, db: AsyncSession):

        self.db = db

    async def retrieve(
        self,
        question: str,
        user_id: UUID,
        top_k: int = 3,
        document_id: UUID | None = None
    ) -> list[RetrievedChunk]:

        try:

            embedding_model = get_embedding_model()

            query_embedding = await embedding_model.aembed_query(
                question
            )

        except Exception as error:

            raise AIProviderError(
                "Failed to generate query embedding"
            ) from error

        if len(query_embedding) != 768:

            raise AIProviderError(
                "Invalid query embedding dimensions"
            )

        distance = DocumentChunk.embedding.cosine_distance(
            query_embedding
        )

        statement = (
            select(
                DocumentChunk.id.label("chunk_id"),
                DocumentChunk.document_id,
                Document.filename,
                DocumentChunk.chunk_index,
                DocumentChunk.page_number,
                DocumentChunk.content,
                distance.label("distance")
            )
            .join(
                Document,
                Document.id == DocumentChunk.document_id
            )
            .where(
                Document.user_id == user_id
            )
        )

        if document_id is not None:

            statement = statement.where(
                Document.id == document_id
            )

        statement = (
            statement
            .order_by(distance.asc())
            .limit(top_k)
        )

        result = await self.db.execute(statement)

        rows = result.mappings().all()

        return [
            RetrievedChunk(
                chunk_id=row["chunk_id"],
                document_id=row["document_id"],
                filename=row["filename"],
                chunk_index=row["chunk_index"],
                page_number=row["page_number"],
                content=row["content"],
                similarity=round(
                    1 - float(row["distance"]),
                    4
                )
            )
            for row in rows
        ]