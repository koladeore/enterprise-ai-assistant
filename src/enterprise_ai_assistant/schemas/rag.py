from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class RAGRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    question: str = Field(
        min_length=1,
        max_length=5000
    )

    provider: Literal["gemini", "groq"] = "gemini"

    document_id: UUID | None = None

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )


class RetrievedChunk(BaseModel):

    chunk_id: int

    document_id: UUID

    filename: str

    chunk_index: int

    page_number: int | None

    content: str

    similarity: float


class RAGSource(RetrievedChunk):

    source_id: int


class RAGResponse(BaseModel):

    question: str

    answer: str

    provider: str

    sources: list[RAGSource]