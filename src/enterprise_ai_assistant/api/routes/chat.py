from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.responses import StreamingResponse

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import (
    get_db,
    AsyncSessionLocal
)

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)

from enterprise_ai_assistant.schemas.chat import (
    ChatRequest,
    ChatResponse
)

from enterprise_ai_assistant.services.chat_service import (
    ChatService
)

from enterprise_ai_assistant.services.conversation_service import (
    ConversationService
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
    ConversationNotFoundError
)


router = APIRouter()


CurrentUser = Annotated[
    User,
    Depends(get_current_user)
]

DatabaseSession = Annotated[
    AsyncSession,
    Depends(get_db)
]


@router.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser,
    db: DatabaseSession
) -> ChatResponse:

    service = ChatService(db)

    try:

        return await service.generate_response(
            message=request.message,
            provider=request.provider,
            conversation_id=request.conversation_id,
            user_id=current_user.id
        )

    except ConversationNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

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


@router.post("/chat/stream")
async def stream_chat(
    request: ChatRequest,
    current_user: CurrentUser,
    db: DatabaseSession
) -> StreamingResponse:

    user_id = current_user.id

    conversation_service = ConversationService(db)

    try:

        await conversation_service.get_owned_conversation(
            request.conversation_id,
            user_id
        )

    except ConversationNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    await db.rollback()

    async def event_stream():

        async with AsyncSessionLocal() as stream_db:

            service = ChatService(stream_db)

            async for event in service.stream_response(
                message=request.message,
                provider=request.provider,
                conversation_id=request.conversation_id,
                user_id=user_id
            ):

                yield event

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )