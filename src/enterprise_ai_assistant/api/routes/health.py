from fastapi import APIRouter

from enterprise_ai_assistant.core.config import settings


router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "app": settings.app_name,
        "environment": settings.app_env
    }