import logging

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError,
    UnsupportedProviderError,
)
from enterprise_ai_assistant.providers.factory import (
    get_chat_model,
)
from enterprise_ai_assistant.prompts.invoice_prompt import (
    invoice_prompt,
)
from enterprise_ai_assistant.schemas.invoice import (
    InvoiceData,
    InvoiceResponse,
)


logger = logging.getLogger(__name__)


class InvoiceService:

    async def extract_invoice(
        self,
        text: str,
        provider: str
    ) -> InvoiceResponse:

        try:
            model = get_chat_model(provider)

            structured_model = model.with_structured_output(
                InvoiceData
            )

            chain = invoice_prompt | structured_model

            result = await chain.ainvoke({
                "text": text
            })

            requires_approval = None

            if (
                result.amount is not None
                and result.currency == "NGN"
            ):
                requires_approval = result.amount >= 100000

            return InvoiceResponse(
                data=result,
                requires_approval=requires_approval,
                provider=provider
            )

        except (AIProviderError, UnsupportedProviderError):
            raise

        except Exception as error:
            logger.exception(
                "Invoice extraction failed for provider: %s",
                provider
            )

            raise AIProviderError(
                "Failed to extract invoice information"
            ) from error