from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from enterprise_ai_assistant.schemas.usage import (
    UsageMetadata
)


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    conversation_id: UUID

    message: str = Field(
        min_length=1,
        max_length=5000
    )

    provider: Literal["gemini", "groq"] = "gemini"


class ChatResponse(BaseModel):

    conversation_id: UUID

    message: str

    response: str

    provider: str

    metadata: UsageMetadata