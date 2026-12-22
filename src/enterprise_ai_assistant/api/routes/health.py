import logging

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.core.config import settings
from enterprise_ai_assistant.db.session import get_db


router = APIRouter()

logger = logging.getLogger(__name__)


@router.get("/health")
async def health(
    db: Annotated[AsyncSession, Depends(get_db)]
) -> dict[str, str]:

    try:
        await db.execute(text("SELECT 1"))

    except Exception as error:
        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        ) from error

    return {
        "status": "healthy",
        "app": settings.app_name,
        "environment": settings.app_env,
        "database": "connected"
    }