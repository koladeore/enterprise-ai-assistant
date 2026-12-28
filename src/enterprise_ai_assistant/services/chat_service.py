import logging

from time import perf_counter
from uuid import UUID
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from langchain_core.messages import AIMessageChunk

from enterprise_ai_assistant.core.config import settings

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
    ConversationNotFoundError,
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model
)

from enterprise_ai_assistant.prompts.chat_prompt import (
    chat_prompt
)

from enterprise_ai_assistant.schemas.chat import (
    ChatResponse
)

from enterprise_ai_assistant.services.usage_service import (
    UsageService
)

from enterprise_ai_assistant.services.memory_service import (
    MemoryService
)

from enterprise_ai_assistant.services.conversation_service import (
    ConversationService
)

from enterprise_ai_assistant.utils.sse import format_sse


logger = logging.getLogger(__name__)


class ChatService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.memory_service = MemoryService(db)

        self.conversation_service = ConversationService(db)

    async def generate_response(
        self,
        message: str,
        provider: str,
        conversation_id: UUID,
        user_id: UUID
    ) -> ChatResponse:

        conversation = (
            await self.conversation_service.get_owned_conversation(
                conversation_id,
                user_id
            )
        )

        history = await self.memory_service.get_history(
            conversation_id
        )

        try:

            model = get_chat_model(provider)

            chain = chat_prompt | model

            start_time = perf_counter()

            response = await chain.ainvoke({
                "app_name": settings.app_name,
                "history": history,
                "message": message
            })

            latency_ms = (
                perf_counter() - start_time
            ) * 1000

            metadata = UsageService.extract_metadata(
                response=response,
                provider=provider,
                latency_ms=latency_ms
            )

        except (
            AIProviderError,
            UnsupportedProviderError
        ):
            raise

        except Exception as error:

            logger.exception(
                "AI request failed for provider: %s",
                provider
            )

            raise AIProviderError(
                "Failed to generate AI response"
            ) from error

        await self.memory_service.save_turn(
            conversation=conversation,
            human_message=message,
            ai_message=response.text,
            provider=provider,
            metadata=metadata
        )

        return ChatResponse(
            conversation_id=conversation_id,
            message=message,
            response=response.text,
            provider=provider,
            metadata=metadata
        )

    async def stream_response(
        self,
        message: str,
        provider: str,
        conversation_id: UUID,
        user_id: UUID
    ) -> AsyncIterator[str]:

        try:

            conversation = (
                await self.conversation_service.get_owned_conversation(
                    conversation_id,
                    user_id
                )
            )

            history = await self.memory_service.get_history(
                conversation_id
            )

            model = get_chat_model(provider)

            chain = chat_prompt | model

            start_time = perf_counter()

            full_response: AIMessageChunk | None = None

            yield format_sse(
                event="start",
                data={
                    "conversation_id": str(conversation_id),
                    "provider": provider
                }
            )

            async for chunk in chain.astream({
                "app_name": settings.app_name,
                "history": history,
                "message": message
            }):

                if full_response is None:
                    full_response = chunk

                else:
                    full_response = full_response + chunk

                if chunk.text:

                    yield format_sse(
                        event="chunk",
                        data={"text": chunk.text}
                    )

            latency_ms = (
                perf_counter() - start_time
            ) * 1000

            if full_response is None:

                raise AIProviderError(
                    "No response received from AI provider"
                )

            metadata = UsageService.extract_metadata(
                response=full_response,
                provider=provider,
                latency_ms=latency_ms
            )

            await self.memory_service.save_turn(
                conversation=conversation,
                human_message=message,
                ai_message=full_response.text,
                provider=provider,
                metadata=metadata
            )

            yield format_sse(
                event="done",
                data={
                    "conversation_id": str(conversation_id),
                    "metadata": metadata.model_dump(
                        mode="json"
                    )
                }
            )

        except ConversationNotFoundError:

            yield format_sse(
                event="error",
                data={
                    "message": "Conversation not found"
                }
            )

        except Exception:

            logger.exception(
                "AI streaming failed for provider: %s",
                provider
            )

            yield format_sse(
                event="error",
                data={
                    "message": "Failed to stream AI response"
                }
            )