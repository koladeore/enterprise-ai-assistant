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
from enterprise_ai_assistant.schemas.chat import (
    ConversationHistoryResponse,
)
from fastapi.responses import StreamingResponse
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
        return await chat_service.generate_response(
            message=request.message,
            provider=request.provider,
            session_id=request.session_id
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

@router.get(
    "/chat/history/{session_id}",
    response_model=ConversationHistoryResponse
)
async def get_conversation_history(
    session_id: str,
    chat_service: Annotated[
        ChatService,
        Depends(ChatService)
    ]
) -> ConversationHistoryResponse:

    history = chat_service.get_conversation_history(
        session_id=session_id
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return history    

@router.post("/chat/stream")
async def stream_chat(
    request: ChatRequest,
    chat_service: Annotated[
        ChatService,
        Depends(ChatService)
    ]
) -> StreamingResponse:

    return StreamingResponse(
        chat_service.stream_response(
            message=request.message,
            provider=request.provider,
            session_id=request.session_id
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )