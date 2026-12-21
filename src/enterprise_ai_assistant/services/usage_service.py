from langchain_core.messages import AIMessage

from enterprise_ai_assistant.core.config import settings
from enterprise_ai_assistant.schemas.usage import UsageMetadata


class UsageService:

    @staticmethod
    def calculate_cost(
        provider: str,
        input_tokens: int | None,
        output_tokens: int | None
    ) -> float | None:

        match provider:

            case "gemini":
                input_price = settings.gemini_input_price
                output_price = settings.gemini_output_price

            case "groq":
                input_price = settings.groq_input_price
                output_price = settings.groq_output_price

            case _:
                return None

        if (
            input_price is None
            or output_price is None
            or input_tokens is None
            or output_tokens is None
        ):
            return None

        input_cost = (
            input_tokens / 1_000_000
        ) * input_price

        output_cost = (
            output_tokens / 1_000_000
        ) * output_price

        return round(input_cost + output_cost, 10)

    @staticmethod
    def extract_metadata(
        response: AIMessage,
        provider: str,
        latency_ms: float
    ) -> UsageMetadata:

        usage = response.usage_metadata or {}
        metadata = response.response_metadata or {}

        input_tokens = usage.get("input_tokens")
        output_tokens = usage.get("output_tokens")
        total_tokens = usage.get("total_tokens")

        configured_model = (
            settings.gemini_model
            if provider == "gemini"
            else settings.groq_model
        )

        model_name = (
            metadata.get("model_name")
            or metadata.get("model")
            or configured_model
        )

        estimated_cost = UsageService.calculate_cost(
            provider=provider,
            input_tokens=input_tokens,
            output_tokens=output_tokens
        )

        return UsageMetadata(
            model=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            latency_ms=round(latency_ms, 2),
            estimated_cost_usd=estimated_cost
        )