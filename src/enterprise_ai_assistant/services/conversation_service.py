from uuid import UUID

from sqlalchemy import select

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.models.conversation import (
    Conversation
)

from enterprise_ai_assistant.models.message import (
    Message
)

from enterprise_ai_assistant.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    MessageResponse,
)

from enterprise_ai_assistant.core.exceptions import (
    ConversationNotFoundError
)


class ConversationService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        user_id: UUID,
        data: ConversationCreate
    ) -> ConversationResponse:

        conversation = Conversation(
            user_id=user_id,
            title=data.title
        )

        self.db.add(conversation)

        await self.db.commit()

        await self.db.refresh(conversation)

        return ConversationResponse.model_validate(
            conversation
        )

    async def get_all(
        self,
        user_id: UUID
    ) -> list[ConversationResponse]:

        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )

        result = await self.db.execute(statement)

        conversations = result.scalars().all()

        return [
            ConversationResponse.model_validate(item)
            for item in conversations
        ]

    async def get_owned_conversation(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> Conversation:

        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )

        result = await self.db.execute(statement)

        conversation = result.scalar_one_or_none()

        if conversation is None:
            raise ConversationNotFoundError(
                "Conversation not found"
            )

        return conversation

    async def get_one(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> ConversationResponse:

        conversation = await self.get_owned_conversation(
            conversation_id,
            user_id
        )

        return ConversationResponse.model_validate(
            conversation
        )

    async def update(
        self,
        conversation_id: UUID,
        user_id: UUID,
        data: ConversationUpdate
    ) -> ConversationResponse:

        conversation = await self.get_owned_conversation(
            conversation_id,
            user_id
        )

        conversation.title = data.title

        await self.db.commit()

        await self.db.refresh(conversation)

        return ConversationResponse.model_validate(
            conversation
        )

    async def delete(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> None:

        conversation = await self.get_owned_conversation(
            conversation_id,
            user_id
        )

        await self.db.delete(conversation)

        await self.db.commit()

    async def get_messages(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> list[MessageResponse]:

        await self.get_owned_conversation(
            conversation_id,
            user_id
        )

        statement = (
            select(Message)
            .where(
                Message.conversation_id == conversation_id
            )
            .order_by(Message.id.asc())
        )

        result = await self.db.execute(statement)

        messages = result.scalars().all()

        return [
            MessageResponse.model_validate(message)
            for message in messages
        ]