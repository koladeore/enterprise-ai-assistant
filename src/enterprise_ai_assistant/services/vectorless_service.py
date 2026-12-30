import logging
from uuid import UUID

from sqlalchemy import select, func, literal_column
from sqlalchemy.ext.asyncio import AsyncSession

from langchain_core.output_parsers import StrOutputParser

from enterprise_ai_assistant.models.document import Document

from enterprise_ai_assistant.models.document_chunk import (
    DocumentChunk
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model
)

from enterprise_ai_assistant.prompts.search_prompt import (
    search_prompt
)

from enterprise_ai_assistant.schemas.rag import (
    RetrievedChunk
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError
)


logger = logging.getLogger(__name__)


class VectorlessService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_search_terms(
        self,
        question: str,
        provider: str
    ) -> str:

        try:

            model = get_chat_model(provider)

            chain = (
                search_prompt
                | model
                | StrOutputParser()
            )

            terms = await chain.ainvoke({
                "question": question
            })

            return terms.strip() or question

        except Exception as error:

            raise AIProviderError(
                "Failed to generate search terms"
            ) from error

    async def retrieve(
        self,
        question: str,
        user_id: UUID,
        provider: str,
        top_k: int = 3,
        document_id: UUID | None = None
    ) -> list[RetrievedChunk]:

        search_terms = await self.generate_search_terms(
            question,
            provider
        )

        logger.debug("Vectorless search terms from %s: %r", provider, search_terms)

        language = literal_column("'english'")

        search_vector = func.to_tsvector(
            language,
            DocumentChunk.content
        )

        # Synonyms are alternatives, so a chunk need not contain every term.
        search_query = func.websearch_to_tsquery(
            language,
            " OR ".join(search_terms.split())
        )

        rank = func.ts_rank(
            search_vector,
            search_query
        )

        statement = (
            select(
                DocumentChunk.id.label("chunk_id"),
                DocumentChunk.document_id,
                Document.filename,
                DocumentChunk.chunk_index,
                DocumentChunk.page_number,
                DocumentChunk.content,
                rank.label("keyword_score")
            )
            .join(
                Document,
                Document.id == DocumentChunk.document_id
            )
            .where(
                Document.user_id == user_id,
                search_vector.op("@@")(search_query)
            )
        )

        if document_id is not None:

            statement = statement.where(
                Document.id == document_id
            )

        statement = (
            statement
            .order_by(rank.desc())
            .limit(top_k)
        )

        result = await self.db.execute(statement)

        return [
            RetrievedChunk(
                chunk_id=row["chunk_id"],
                document_id=row["document_id"],
                filename=row["filename"],
                chunk_index=row["chunk_index"],
                page_number=row["page_number"],
                content=row["content"],
                keyword_score=float(
                    row["keyword_score"]
                )
            )
            for row in result.mappings().all()
        ]
