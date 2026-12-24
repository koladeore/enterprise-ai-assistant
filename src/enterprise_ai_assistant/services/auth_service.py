from sqlalchemy import select

from sqlalchemy.exc import IntegrityError

from sqlalchemy.ext.asyncio import AsyncSession

from starlette.concurrency import run_in_threadpool

from enterprise_ai_assistant.models.user import User, UserRole

from enterprise_ai_assistant.schemas.auth import (
    UserRegister,
    UserResponse,
)

from enterprise_ai_assistant.core.security import hash_password

from enterprise_ai_assistant.core.exceptions import (
    UserAlreadyExistsError,
)
from enterprise_ai_assistant.core.config import settings

from enterprise_ai_assistant.core.security import (
    verify_password,
    create_access_token
)

from enterprise_ai_assistant.schemas.auth import (
    UserLogin,
    TokenResponse
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidCredentialsError
)

class AuthService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(
        self,
        data: UserRegister
    ) -> UserResponse:

        email = str(data.email).lower()

        statement = select(User).where(
            User.email == email
        )

        result = await self.db.execute(statement)

        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise UserAlreadyExistsError(
                "A user with this email already exists"
            )

        hashed_password = await run_in_threadpool(
            hash_password,
            data.password
        )

        user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            email=email,
            hashed_password=hashed_password,
            role=UserRole.EMPLOYEE
        )

        self.db.add(user)

        try:
            await self.db.commit()

        except IntegrityError as error:

            await self.db.rollback()

            if getattr(error.orig, "sqlstate", None) == "23505":
                raise UserAlreadyExistsError(
                    "A user with this email already exists"
                ) from error

            raise

        await self.db.refresh(user)

        return UserResponse.model_validate(user)

    async def login(
        self,
        data: UserLogin
    ) -> TokenResponse:

        email = str(data.email).lower()

        statement = select(User).where(
            User.email == email
        )

        result = await self.db.execute(statement)

        user = result.scalar_one_or_none()

        if user is None:
            raise InvalidCredentialsError(
                "Invalid email or password"
            )

        is_valid = await run_in_threadpool(
            verify_password,
            data.password,
            user.hashed_password
        )

        if not is_valid or not user.is_active:
            raise InvalidCredentialsError(
                "Invalid email or password"
            )

        access_token = create_access_token(user.id)

        return TokenResponse(
            access_token=access_token,
            expires_in=(
                settings.access_token_expire_minutes * 60
            )
        )
