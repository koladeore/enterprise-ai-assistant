import logging

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model,
)
from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)


logger = logging.getLogger(__name__)


class ChatService:

    async def generate_response(
        self,
        message: str,
        provider: str
    ) -> str:

        try:
            model = get_chat_model(provider)

            messages = [
                SystemMessage(
                    content=(
                        "You are an enterprise AI assistant. "
                        "Provide clear, accurate and helpful answers. "
                        "If you are unsure, acknowledge it."
                    )
                ),
                HumanMessage(content=message)
            ]

            response = await model.ainvoke(messages)

            return response.text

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