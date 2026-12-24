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

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)
router = APIRouter()


def get_user_session_id(
    user: User,
    session_id: str
) -> str:

    return f"{user.id}:{session_id}"


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: Annotated[
        ChatService,
        Depends(ChatService)
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
) -> ChatResponse:

    session_id = get_user_session_id(
        current_user,
        request.session_id
    )

    try:
        response = await chat_service.generate_response(
            message=request.message,
            provider=request.provider,
            session_id=session_id
        )

        response.session_id = request.session_id

        return response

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
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
) -> ConversationHistoryResponse:

    user_session_id = get_user_session_id(
        current_user,
        session_id
    )

    history = chat_service.get_conversation_history(
        session_id=user_session_id
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    history.session_id = session_id

    return history


@router.post("/chat/stream")
async def stream_chat(
    request: ChatRequest,
    chat_service: Annotated[
        ChatService,
        Depends(ChatService)
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
) -> StreamingResponse:

    session_id = get_user_session_id(
        current_user,
        request.session_id
    )

    return StreamingResponse(
        chat_service.stream_response(
            message=request.message,
            provider=request.provider,
            session_id=session_id,
            public_session_id=request.session_id
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
