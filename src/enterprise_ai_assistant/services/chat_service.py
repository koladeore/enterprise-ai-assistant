import logging

from time import perf_counter

from langchain_core.runnables.history import (
    RunnableWithMessageHistory,
)

from enterprise_ai_assistant.core.config import settings

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model,
)

from enterprise_ai_assistant.prompts.chat_prompt import (
    chat_prompt,
)

from enterprise_ai_assistant.memory.chat_history import (
    get_session_history,
)

from enterprise_ai_assistant.schemas.chat import (
    ChatResponse,
)

from enterprise_ai_assistant.services.usage_service import (
    UsageService,
)

from enterprise_ai_assistant.memory.chat_history import (
    session_store,
)

from enterprise_ai_assistant.schemas.chat import (
    ConversationMessage,
    ConversationHistoryResponse,
)

logger = logging.getLogger(__name__)


class ChatService:

    async def generate_response(
        self,
        message: str,
        provider: str,
        session_id: str
    ) -> ChatResponse:

        try:
            model = get_chat_model(provider)

            chain = chat_prompt | model

            chain_with_history = RunnableWithMessageHistory(
                chain,
                get_session_history,
                input_messages_key="message",
                history_messages_key="history"
            )

            start_time = perf_counter()

            response = await chain_with_history.ainvoke(
                {
                    "app_name": settings.app_name,
                    "message": message
                },
                config={
                    "configurable": {
                        "session_id": session_id
                    }
                }
            )

            latency_ms = (
                perf_counter() - start_time
            ) * 1000

            metadata = UsageService.extract_metadata(
                response=response,
                provider=provider,
                latency_ms=latency_ms
            )

            logger.info(
                "AI request completed: provider=%s "
                "model=%s tokens=%s latency_ms=%s",
                provider,
                metadata.model,
                metadata.total_tokens,
                metadata.latency_ms
            )

            return ChatResponse(
                session_id=session_id,
                message=message,
                response=response.text,
                provider=provider,
                metadata=metadata
            )

        except (AIProviderError, UnsupportedProviderError):
            raise

        except Exception as error:
            logger.exception(
                "AI request failed for provider: %s",
                provider
            )

            raise AIProviderError(
                "Failed to generate AI response"
            ) from error
    def get_conversation_history(
        self,
        session_id: str
    ) -> ConversationHistoryResponse | None:

        history = session_store.get(session_id)

        if history is None:
            return None

        messages = [
            ConversationMessage(
                role=message.type,
                content=message.text
            )
            for message in history.messages
            if message.type in ("human", "ai")
        ]

        return ConversationHistoryResponse(
            session_id=session_id,
            messages=messages
        )    