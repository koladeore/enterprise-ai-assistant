from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)
from enterprise_ai_assistant.schemas.invoice import (
    InvoiceRequest,
    InvoiceResponse,
)
from enterprise_ai_assistant.services.invoice_service import (
    InvoiceService,
)
from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)


router = APIRouter()


@router.post(
    "/invoices/extract",
    response_model=InvoiceResponse,
    dependencies=[Depends(get_current_user)]
)
async def extract_invoice(
    request: InvoiceRequest,
    invoice_service: Annotated[
        InvoiceService,
        Depends(InvoiceService)
    ]
) -> InvoiceResponse:

    try:
        return await invoice_service.extract_invoice(
            text=request.text,
            provider=request.provider
        )

    except UnsupportedProviderError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except AIProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error
