from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

import hashlib
import secrets

from pwdlib import PasswordHash

from enterprise_ai_assistant.core.config import settings


password_hash = PasswordHash.recommended()


if not settings.jwt_secret_key:
    raise RuntimeError("JWT_SECRET_KEY is not configured")

if settings.jwt_algorithm != "HS256":
    raise RuntimeError("Unsupported JWT algorithm")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )


def create_access_token(user_id: UUID) -> str:

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )


def decode_access_token(token: str) -> UUID:

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "type", "iat", "exp"]
        }
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    try:
        return UUID(payload["sub"])

    except (ValueError, TypeError) as error:
        raise jwt.InvalidTokenError(
            "Invalid token subject"
        ) from error
def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()    