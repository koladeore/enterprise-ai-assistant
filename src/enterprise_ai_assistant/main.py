from fastapi import FastAPI

from enterprise_ai_assistant.api.routes.health import (
    router as health_router,
)
from enterprise_ai_assistant.api.routes.chat import (
    router as chat_router,
)
from enterprise_ai_assistant.api.routes.invoice import (
    router as invoice_router,
)
from enterprise_ai_assistant.api.routes.auth import (
    router as auth_router,
)
from enterprise_ai_assistant.core.config import settings
from contextlib import asynccontextmanager

from enterprise_ai_assistant.db.session import engine
from enterprise_ai_assistant.api.routes.conversation import (
    router as conversation_router
)
from enterprise_ai_assistant.api.routes.document import (
    router as document_router
)
from enterprise_ai_assistant.api.routes.rag import (
    router as rag_router
)
from enterprise_ai_assistant.api.routes.agent import (
    router as agent_router
)
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s"
)
@asynccontextmanager
async def lifespan(app: FastAPI):

    try:
        yield

    finally:
        await engine.dispose()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    chat_router,
    prefix="/api/v1",
    tags=["Chat"]
)
app.include_router(
    invoice_router,
    prefix="/api/v1",
    tags=["Invoices"]
)

app.include_router(
    auth_router,
    prefix="/api/v1",
    tags=["Authentication"]
)
app.include_router(
    conversation_router,
    prefix="/api/v1",
    tags=["Conversations"]
)

app.include_router(
    document_router,
    prefix="/api/v1",
    tags=["Documents"]
)

app.include_router(
    rag_router,
    prefix="/api/v1",
    tags=["RAG"]
)

app.include_router(
    agent_router,
    prefix="/api/v1",
    tags=["AI Agent"]
)

@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": f"Welcome to {settings.app_name}"
    }
