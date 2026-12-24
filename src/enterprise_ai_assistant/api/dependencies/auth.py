from typing import Annotated

import jwt

from fastapi import Depends, HTTPException, status

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import get_db

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.core.security import (
    decode_access_token
)


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme)
    ],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise credentials_exception

    try:
        user_id = decode_access_token(
            credentials.credentials
        )

    except jwt.InvalidTokenError as error:
        raise credentials_exception from error

    user = await db.get(User, user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user