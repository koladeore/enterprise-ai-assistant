from langchain_core.language_models import BaseChatModel

from enterprise_ai_assistant.providers.gemini import (
    get_gemini_model,
)
from enterprise_ai_assistant.providers.groq import (
    get_groq_model,
)
from enterprise_ai_assistant.core.exceptions import (
    UnsupportedProviderError,
)


def get_chat_model(provider: str) -> BaseChatModel:

    match provider:

        case "gemini":
            return get_gemini_model()

        case "groq":
            return get_groq_model()

        case _:
            raise UnsupportedProviderError(
                f"Unsupported AI provider: {provider}"
            )