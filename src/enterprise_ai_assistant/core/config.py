import os
from dotenv import load_dotenv

load_dotenv()

def get_optional_float(name: str) -> float | None:

    value = os.getenv(name)

    if value is None or not value.strip():
        return None

    return float(value)

class Settings:
    def __init__(self) -> None:
        self.app_name: str = os.getenv(
            "APP_NAME", "Enterprise AI Assistant"
        )

        self.app_env: str = os.getenv(
            "APP_ENV", "development"
        )

        self.app_port: int = int(
            os.getenv("APP_PORT", "8000")
        )

        self.google_api_key: str | None = os.getenv(
            "GOOGLE_API_KEY"
        )

        self.groq_api_key: str | None = os.getenv(
            "GROQ_API_KEY"
        )
        self.gemini_model: str = os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash-lite"
        )
        self.groq_model: str = os.getenv(
            "GROQ_MODEL", "qwen/qwen3.8-27b"
        )
        self.gemini_input_price = get_optional_float(
            "GEMINI_INPUT_PRICE_PER_MILLION"
        )

        self.gemini_output_price = get_optional_float(
            "GEMINI_OUTPUT_PRICE_PER_MILLION"
        )

        self.groq_input_price = get_optional_float(
            "GROQ_INPUT_PRICE_PER_MILLION"
        )

        self.groq_output_price = get_optional_float(
            "GROQ_OUTPUT_PRICE_PER_MILLION"
        )
        self.database_url: str | None = os.getenv(
            "DATABASE_URL"
        )
        self.jwt_secret_key: str | None = os.getenv(
            "JWT_SECRET_KEY"
        )
        self.jwt_algorithm: str = os.getenv(
            "JWT_ALGORITHM", "HS256"
        )
        self.access_token_expire_minutes: int = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
        )
        self.refresh_token_expire_days: int = int(
            os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
        )
        self.gemini_embedding_model: str = os.getenv(
            "GEMINI_EMBEDDING_MODEL",
            "gemini-embedding-001"
        )
        self.embedding_dimensions: int = int(
            os.getenv("EMBEDDING_DIMENSIONS", "768")
        )
settings = Settings()