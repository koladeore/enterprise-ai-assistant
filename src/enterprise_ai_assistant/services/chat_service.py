import logging

from langchain_core.output_parsers import StrOutputParser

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


logger = logging.getLogger(__name__)


class ChatService:

    async def generate_response(
        self,
        message: str,
        provider: str
    ) -> str:

        try:
            model = get_chat_model(provider)

            chain = chat_prompt | model | StrOutputParser()

            response = await chain.ainvoke({
                "app_name": settings.app_name,
                "message": message
            })

            return response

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