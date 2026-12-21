from pydantic import BaseModel, Field


class UsageMetadata(BaseModel):

    model: str

    input_tokens: int | None = Field(
        default=None,
        ge=0
    )

    output_tokens: int | None = Field(
        default=None,
        ge=0
    )

    total_tokens: int | None = Field(
        default=None,
        ge=0
    )

    latency_ms: float = Field(ge=0)

    estimated_cost_usd: float | None = Field(
        default=None,
        ge=0
    )