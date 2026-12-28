from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID

    user_id: UUID

    filename: str

    file_type: str

    file_size: int

    chunk_count: int

    created_at: datetime


class DocumentChunkResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    document_id: UUID

    chunk_index: int

    page_number: int | None

    content: str