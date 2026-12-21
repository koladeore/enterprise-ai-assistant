from typing import Literal

from pydantic import BaseModel, Field, ConfigDict

from enterprise_ai_assistant.schemas.usage import (
    UsageMetadata,
)


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    message: str = Field(
        min_length=1,
        max_length=5000
    )

    provider: Literal["gemini", "groq"] = "gemini"

    session_id: str = Field(
        min_length=1,
        max_length=100
    )


class ChatResponse(BaseModel):

    session_id: str

    message: str

    response: str

    provider: str

    metadata: UsageMetadata

class ConversationMessage(BaseModel):

    role: Literal["human", "ai"]

    content: str


class ConversationHistoryResponse(BaseModel):

    session_id: str

    messages: list[ConversationMessage]