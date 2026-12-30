import logging

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from langchain_core.output_parsers import StrOutputParser

from enterprise_ai_assistant.services.retrieval_service import (
    RetrievalService
)
from enterprise_ai_assistant.services.vectorless_service import (
    VectorlessService
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model
)

from enterprise_ai_assistant.prompts.rag_prompt import (
    rag_prompt
)

from enterprise_ai_assistant.schemas.rag import (
    RAGRequest,
    RAGResponse,
    RAGSource,
    RetrievedChunk,
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)


logger = logging.getLogger(__name__)


class RAGService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.retrieval_service = RetrievalService(db)
        self.vectorless_service = VectorlessService(db)

    async def prepare_context(
        self,
        request: RAGRequest,
        user_id: UUID
    ) -> list[RetrievedChunk]:
        if request.retrieval_mode == "vectorless":
            chunks = await self.vectorless_service.retrieve(
                question=request.question,
                user_id=user_id,
                provider=request.provider,
                top_k=request.top_k,
                document_id=request.document_id
            )
        else:
            chunks = await self.retrieval_service.retrieve(
                question=request.question,
                user_id=user_id,
                top_k=request.top_k,
                document_id=request.document_id
            )

        await self.db.rollback()
        return chunks

    async def ask(
        self,
        request: RAGRequest,
        user_id: UUID
    ) -> RAGResponse:

        chunks = await self.prepare_context(request, user_id)

        if not chunks:

            return RAGResponse(
                question=request.question,
                answer="No relevant documents were found.",
                provider=request.provider,
                retrieval_mode=request.retrieval_mode,
                sources=[]
            )

        sources = [
            RAGSource(
                source_id=index,
                **chunk.model_dump()
            )
            for index, chunk in enumerate(
                chunks,
                start=1
            )
        ]

        context_parts = []

        for source in sources:

            context_parts.append(
                f"Source [{source.source_id}]\n"
                f"Filename: {source.filename}\n"
                f"Page: {source.page_number or 'N/A'}\n"
                f"Content:\n{source.content}"
            )

        context = "\n\n---\n\n".join(
            context_parts
        )

        try:

            model = get_chat_model(
                request.provider
            )

            chain = (
                rag_prompt
                | model
                | StrOutputParser()
            )

            answer = await chain.ainvoke({
                "context": context,
                "question": request.question
            })

            return RAGResponse(
                question=request.question,
                answer=answer,
                provider=request.provider,
                retrieval_mode=request.retrieval_mode,
                sources=sources
            )

        except (
            AIProviderError,
            UnsupportedProviderError
        ):
            raise

        except Exception as error:

            logger.exception(
                "RAG generation failed"
            )

            raise AIProviderError(
                "Failed to generate RAG response"
            ) from error
