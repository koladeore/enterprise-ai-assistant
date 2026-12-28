from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    DocumentNotFoundError,
    DocumentTooLargeError,
    InvalidDocumentError,
)
from enterprise_ai_assistant.models.document import Document
from enterprise_ai_assistant.models.document_chunk import DocumentChunk
from enterprise_ai_assistant.providers.embeddings import get_embedding_model
from enterprise_ai_assistant.services.document_loader import DocumentLoader
from enterprise_ai_assistant.services.text_splitter import TextSplitter
from enterprise_ai_assistant.schemas.document import (
    DocumentChunkResponse,
    DocumentResponse,
)


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MiB


class DocumentService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def ingest(
        self,
        user_id: UUID,
        filename: str,
        content: bytes,
    ) -> DocumentResponse:
        if len(content) > MAX_FILE_SIZE:
            raise DocumentTooLargeError("File exceeds the 10 MiB limit")
        if not content:
            raise InvalidDocumentError("File is empty")
        if not filename or len(filename) > 255 or "\x00" in filename:
            raise InvalidDocumentError("Invalid filename")

        file_type = Path(filename).suffix.lower().lstrip(".")
        documents = await DocumentLoader.aload(content, file_type)
        chunks = await run_in_threadpool(TextSplitter().split, documents)
        texts = [chunk.page_content for chunk in chunks]
        if not texts or any("\x00" in text for text in texts):
            raise InvalidDocumentError("Document contains invalid text")

        try:
            model = get_embedding_model()
            embeddings = await model.aembed_documents(texts)
        except AIProviderError:
            raise
        except Exception as error:
            raise AIProviderError("Unable to generate document embeddings") from error

        dimension = DocumentChunk.embedding.type.dim
        if len(embeddings) != len(chunks) or any(
            len(vector) != dimension for vector in embeddings
        ):
            raise AIProviderError("Unexpected embedding count or dimension")

        async with self.db.begin():
            document = Document(
                user_id=user_id,
                filename=filename,
                file_type=file_type,
                file_size=len(content),
                chunk_count=len(chunks),
            )
            self.db.add(document)
            await self.db.flush()

            for index, (chunk, vector) in enumerate(zip(chunks, embeddings, strict=True)):
                self.db.add(DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    page_number=chunk.metadata.get("page_number"),
                    content=chunk.page_content,
                    embedding=vector,
                ))

            return DocumentResponse.model_validate(document)

    async def get_all(
        self,
        user_id: UUID
    ) -> list[DocumentResponse]:

        statement = (
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
        )

        result = await self.db.execute(statement)

        return [
            DocumentResponse.model_validate(document)
            for document in result.scalars().all()
        ]

    async def get_owned_document(
        self,
        document_id: UUID,
        user_id: UUID
    ) -> Document:

        statement = select(Document).where(
            Document.id == document_id,
            Document.user_id == user_id
        )

        result = await self.db.execute(statement)

        document = result.scalar_one_or_none()

        if document is None:
            raise DocumentNotFoundError(
                "Document not found"
            )

        return document

    async def get_chunks(
        self,
        document_id: UUID,
        user_id: UUID
    ) -> list[DocumentChunkResponse]:

        await self.get_owned_document(
            document_id,
            user_id
        )

        statement = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
            .order_by(DocumentChunk.chunk_index.asc())
        )

        result = await self.db.execute(statement)

        return [
            DocumentChunkResponse.model_validate(chunk)
            for chunk in result.scalars().all()
        ]

    async def delete(
        self,
        document_id: UUID,
        user_id: UUID
    ) -> None:

        document = await self.get_owned_document(
            document_id,
            user_id
        )

        await self.db.delete(document)

        await self.db.commit()
