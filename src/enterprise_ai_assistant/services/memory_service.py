from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select

from sqlalchemy.ext.asyncio import AsyncSession

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
)

from enterprise_ai_assistant.models.conversation import Conversation
from enterprise_ai_assistant.models.message import (
    Message,
    MessageRole
)
from enterprise_ai_assistant.schemas.usage import UsageMetadata
from datetime import datetime, timezone

from enterprise_ai_assistant.models.conversation import (
    Conversation
)

from enterprise_ai_assistant.schemas.usage import (
    UsageMetadata
)

class MemoryService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_history(
        self,
        conversation_id: UUID,
        limit: int = 20
    ) -> list[BaseMessage]:

        statement = (
            select(Message)
            .where(
                Message.conversation_id == conversation_id
            )
            .order_by(Message.id.desc())
            .limit(limit)
        )

        result = await self.db.execute(statement)

        messages = result.scalars().all()

        history: list[BaseMessage] = []

        for message in reversed(messages):

            if message.role == MessageRole.HUMAN:

                history.append(
                    HumanMessage(content=message.content)
                )

            elif message.role == MessageRole.AI:

                history.append(
                    AIMessage(content=message.content)
                )

        return history

    async def save_turn(
        self,
        conversation: Conversation,
        human_message: str,
        ai_message: str,
        provider: str,
        metadata: UsageMetadata
    ) -> None:

        human_record = Message(
            conversation_id=conversation.id,
            role=MessageRole.HUMAN,
            content=human_message
        )

        ai_record = Message(
            conversation_id=conversation.id,
            role=MessageRole.AI,
            content=ai_message,
            provider=provider,
            model=metadata.model,
            input_tokens=metadata.input_tokens,
            output_tokens=metadata.output_tokens,
            total_tokens=metadata.total_tokens,
            latency_ms=metadata.latency_ms,
            estimated_cost_usd=metadata.estimated_cost_usd
        )

        self.db.add_all([
            human_record,
            ai_record
        ])

        conversation.updated_at = datetime.now(
            timezone.utc
        )

        try:
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise
