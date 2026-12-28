from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings
)

from enterprise_ai_assistant.core.config import settings

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError
)


def get_embedding_model() -> GoogleGenerativeAIEmbeddings:

    if not settings.google_api_key:
        raise AIProviderError(
            "Google API key is not configured"
        )

    return GoogleGenerativeAIEmbeddings(
        model=settings.gemini_embedding_model,
        google_api_key=settings.google_api_key,
        output_dimensionality=settings.embedding_dimensions
    )