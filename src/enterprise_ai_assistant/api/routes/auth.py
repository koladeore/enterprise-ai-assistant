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
from enterprise_ai_assistant.schemas.auth import (
    UserLogin,
    TokenResponse
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidCredentialsError
)

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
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
@router.post(
    "/login",
    response_model=TokenResponse
)
async def login(
    request: UserLogin,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> TokenResponse:

    auth_service = AuthService(db)

    try:
        return await auth_service.login(request)

    except InvalidCredentialsError as error:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"}
        ) from error    


@router.get(
    "/me",
    response_model=UserResponse
)
async def get_me(
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
) -> UserResponse:

    return UserResponse.model_validate(
        current_user
    )
