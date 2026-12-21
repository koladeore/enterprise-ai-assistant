import logging

from time import perf_counter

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
from enterprise_ai_assistant.schemas.chat import (
    ChatResponse,
)
from enterprise_ai_assistant.services.usage_service import (
    UsageService,
)


logger = logging.getLogger(__name__)


class ChatService:

    async def generate_response(
        self,
        message: str,
        provider: str
    ) -> ChatResponse:

        try:
            model = get_chat_model(provider)

            chain = chat_prompt | model

            start_time = perf_counter()

            response = await chain.ainvoke({
                "app_name": settings.app_name,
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

            logger.info(
                "AI request completed: provider=%s "
                "model=%s tokens=%s latency_ms=%s",
                provider,
                metadata.model,
                metadata.total_tokens,
                metadata.latency_ms
            )

            return ChatResponse(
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