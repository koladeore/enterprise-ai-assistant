from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import get_db

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)

from enterprise_ai_assistant.services.conversation_service import (
    ConversationService
)

from enterprise_ai_assistant.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    MessageResponse,
)

from enterprise_ai_assistant.core.exceptions import (
    ConversationNotFoundError
)


router = APIRouter(prefix="/conversations")


CurrentUser = Annotated[
    User,
    Depends(get_current_user)
]

DatabaseSession = Annotated[
    AsyncSession,
    Depends(get_db)
]


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_conversation(
    request: ConversationCreate,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    return await service.create(
        current_user.id,
        request
    )


@router.get(
    "",
    response_model=list[ConversationResponse]
)
async def get_conversations(
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    return await service.get_all(
        current_user.id
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse
)
async def get_conversation(
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    try:
        return await service.get_one(
            conversation_id,
            current_user.id
        )

    except ConversationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.patch(
    "/{conversation_id}",
    response_model=ConversationResponse
)
async def update_conversation(
    conversation_id: UUID,
    request: ConversationUpdate,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    try:
        return await service.update(
            conversation_id,
            current_user.id,
            request
        )

    except ConversationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_conversation(
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    try:
        await service.delete(
            conversation_id,
            current_user.id
        )

        return Response(status_code=204)

    except ConversationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
async def get_messages(
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = ConversationService(db)

    try:
        return await service.get_messages(
            conversation_id,
            current_user.id
        )

    except ConversationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error