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

    retrieval_mode: Literal[
        "vector",
        "vectorless"
    ] = "vector"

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

    similarity: float | None = None

    keyword_score: float | None = None


class RAGSource(RetrievedChunk):

    source_id: int


class RAGResponse(BaseModel):

    question: str

    answer: str

    provider: str

    retrieval_mode: Literal[
        "vector",
        "vectorless"
    ] = "vector"

    sources: list[RAGSource]
