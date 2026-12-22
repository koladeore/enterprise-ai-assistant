from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import get_db

from enterprise_ai_assistant.schemas.auth import (
    UserRegister,
    UserResponse,
)

from enterprise_ai_assistant.services.auth_service import (
    AuthService,
)

from enterprise_ai_assistant.core.exceptions import (
    UserAlreadyExistsError,
)


router = APIRouter(prefix="/auth")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(
    request: UserRegister,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> UserResponse:

    auth_service = AuthService(db)

    try:
        return await auth_service.register(request)

    except UserAlreadyExistsError as error:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error