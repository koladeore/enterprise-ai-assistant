from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Response,
)

from sqlalchemy.ext.asyncio import AsyncSession

from enterprise_ai_assistant.db.session import get_db

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)

from enterprise_ai_assistant.services.document_service import (
    DocumentService,
    MAX_FILE_SIZE,
)

from enterprise_ai_assistant.schemas.document import (
    DocumentResponse,
    DocumentChunkResponse,
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidDocumentError,
    DocumentTooLargeError,
    DocumentNotFoundError,
    AIProviderError,
)


router = APIRouter(prefix="/documents")


CurrentUser = Annotated[
    User,
    Depends(get_current_user)
]

DatabaseSession = Annotated[
    AsyncSession,
    Depends(get_db)
]


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=201
)
async def upload_document(
    file: Annotated[UploadFile, File()],
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = DocumentService(db)

    user_id = current_user.id

    await db.rollback()

    try:

        content = await file.read(
            MAX_FILE_SIZE + 1
        )

        return await service.ingest(
            user_id=user_id,
            filename=file.filename or "",
            content=content
        )

    except DocumentTooLargeError as error:
        raise HTTPException(
            status_code=413,
            detail=str(error)
        ) from error

    except InvalidDocumentError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except AIProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    finally:
        await file.close()


@router.get(
    "",
    response_model=list[DocumentResponse]
)
async def get_documents(
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = DocumentService(db)

    return await service.get_all(
        current_user.id
    )


@router.get(
    "/{document_id}/chunks",
    response_model=list[DocumentChunkResponse]
)
async def get_document_chunks(
    document_id: UUID,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = DocumentService(db)

    try:

        return await service.get_chunks(
            document_id,
            current_user.id
        )

    except DocumentNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.delete(
    "/{document_id}",
    status_code=204
)
async def delete_document(
    document_id: UUID,
    current_user: CurrentUser,
    db: DatabaseSession
):

    service = DocumentService(db)

    try:

        await service.delete(
            document_id,
            current_user.id
        )

        return Response(status_code=204)

    except DocumentNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error