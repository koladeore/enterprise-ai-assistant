from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class InvoiceRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(
        min_length=10,
        max_length=20000
    )

    provider: Literal["gemini", "groq"] = "gemini"


class InvoiceData(BaseModel):

    invoice_number: str | None = Field(
        description="The unique invoice reference number"
    )

    vendor: str | None = Field(
        description="The company or person issuing the invoice"
    )

    amount: float | None = Field(
        ge=0,
        description="The total invoice amount"
    )

    currency: str | None = Field(
        description="The ISO currency code, such as NGN or USD"
    )

    category: Literal[
        "software",
        "hardware",
        "services",
        "travel",
        "utilities",
        "other"
    ] | None = Field(
        description="The expense category"
    )

    invoice_date: date | None = Field(
        description="The date the invoice was issued"
    )

    due_date: date | None = Field(
        description="The payment due date"
    )


class InvoiceResponse(BaseModel):
    data: InvoiceData
    requires_approval: bool | None
    provider: str