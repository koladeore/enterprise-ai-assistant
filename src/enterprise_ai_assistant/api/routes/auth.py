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
from fastapi import Response

from enterprise_ai_assistant.schemas.auth import (
    RefreshTokenRequest
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidRefreshTokenError
)
from enterprise_ai_assistant.models.user import UserRole

from enterprise_ai_assistant.api.dependencies.auth import (
    require_roles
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
@router.post(
    "/refresh",
    response_model=TokenResponse
)
async def refresh(
    request: RefreshTokenRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> TokenResponse:

    auth_service = AuthService(db)

    try:
        return await auth_service.refresh(
            request.refresh_token
        )

    except InvalidRefreshTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        ) from error

@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT
)
async def logout(
    request: RefreshTokenRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> Response:

    auth_service = AuthService(db)

    await auth_service.logout(
        request.refresh_token
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
@router.get("/admin-check")
async def admin_check(
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.ADMIN))
    ]
) -> dict[str, str]:

    return {
        "message": "Admin access granted",
        "email": current_user.email
    }