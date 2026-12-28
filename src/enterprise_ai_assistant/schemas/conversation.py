from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from enterprise_ai_assistant.models.message import MessageRole


class ConversationCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=255
    )


class ConversationUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    title: str = Field(
        min_length=1,
        max_length=255
    )


class ConversationResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: UUID
    role: MessageRole
    content: str

    provider: str | None
    model: str | None

    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None

    latency_ms: float | None
    estimated_cost_usd: float | None

    created_at: datetime