from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)

from enterprise_ai_assistant.models.user import UserRole


class UserRegister(BaseModel):

    first_name: str = Field(
        min_length=1,
        max_length=100
    )

    last_name: str = Field(
        min_length=1,
        max_length=100
    )

    email: EmailStr = Field(max_length=255)

    password: str = Field(
        min_length=12,
        max_length=128
    )

    @field_validator("first_name", "last_name", mode="before")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()

        return value


class UserResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime
class UserLogin(BaseModel):

    email: EmailStr = Field(max_length=255)

    password: str = Field(
        min_length=1,
        max_length=128
    )


class TokenResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"

    expires_in: int

class RefreshTokenRequest(BaseModel):

    refresh_token: str = Field(
        min_length=1,
        max_length=256
    )    