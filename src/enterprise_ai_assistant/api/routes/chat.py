from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from enterprise_ai_assistant.schemas.chat import (
    ChatRequest,
    ChatResponse,
)
from enterprise_ai_assistant.services.chat_service import (
    ChatService,
)
from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: Annotated[
        ChatService,
        Depends(ChatService)
    ]
) -> ChatResponse:

    try:
        response = await chat_service.generate_response(
            message=request.message,
            provider=request.provider
        )

    except UnsupportedProviderError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except AIProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    return ChatResponse(
        message=request.message,
        response=response,
        provider=request.provider
    )