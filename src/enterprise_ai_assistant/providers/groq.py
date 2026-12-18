from langchain_groq import ChatGroq

from enterprise_ai_assistant.core.config import settings
from enterprise_ai_assistant.core.exceptions import AIProviderError


def get_groq_model() -> ChatGroq:

    if not settings.groq_api_key:
        raise AIProviderError(
            "Groq API key is not configured"
        )

    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.3,
        max_tokens=2048,
        timeout=60,
        max_retries=2
    )