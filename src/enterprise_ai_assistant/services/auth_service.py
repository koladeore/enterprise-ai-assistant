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
from datetime import datetime, timedelta, timezone

from enterprise_ai_assistant.models.refresh_token import (
    RefreshToken
)

from enterprise_ai_assistant.core.security import (
    generate_refresh_token,
    hash_refresh_token
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidRefreshTokenError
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

        tokens = self._create_tokens(user)
        await self.db.commit()
        return tokens

    def _create_tokens(self, user: User) -> TokenResponse:

        access_token = create_access_token(user.id)

        refresh_token = generate_refresh_token()

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.refresh_token_expire_days
        )

        token_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at
        )

        self.db.add(token_record)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=(
                settings.access_token_expire_minutes * 60
            )
        )

    async def refresh(
        self,
        refresh_token: str
    ) -> TokenResponse:

        token_hash = hash_refresh_token(refresh_token)

        statement = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        ).with_for_update()

        result = await self.db.execute(statement)

        token_record = result.scalar_one_or_none()

        now = datetime.now(timezone.utc)

        if (
            token_record is None
            or token_record.revoked_at is not None
            or token_record.expires_at <= now
        ):
            raise InvalidRefreshTokenError(
                "Invalid or expired refresh token"
            )

        user = await self.db.get(
            User,
            token_record.user_id
        )

        if user is None or not user.is_active:
            raise InvalidRefreshTokenError(
                "Invalid or expired refresh token"
            )

        token_record.revoked_at = now

        tokens = self._create_tokens(user)

        await self.db.commit()

        return tokens

    async def logout(
        self,
        refresh_token: str
    ) -> None:

        token_hash = hash_refresh_token(refresh_token)

        statement = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        ).with_for_update()

        result = await self.db.execute(statement)

        token_record = result.scalar_one_or_none()

        if (
            token_record is not None
            and token_record.revoked_at is None
        ):
            token_record.revoked_at = datetime.now(
                timezone.utc
            )

        await self.db.commit()
