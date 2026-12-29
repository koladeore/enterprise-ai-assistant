from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import get_db

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)

from enterprise_ai_assistant.schemas.rag import (
    RAGRequest,
    RAGResponse,
)

from enterprise_ai_assistant.services.rag_service import (
    RAGService
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)


router = APIRouter(prefix="/rag")


@router.post(
    "/ask",
    response_model=RAGResponse
)
async def ask_question(
    request: RAGRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ],
    db: Annotated[
        AsyncSession,
        Depends(get_db)
    ]
):

    user_id = current_user.id

    await db.rollback()

    service = RAGService(db)

    try:

        return await service.ask(
            request=request,
            user_id=user_id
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