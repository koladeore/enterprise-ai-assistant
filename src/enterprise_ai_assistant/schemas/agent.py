from typing import Literal, Any

from pydantic import BaseModel, Field, ConfigDict


class AgentRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    message: str = Field(
        min_length=1,
        max_length=5000
    )

    provider: Literal["gemini", "groq"] = "gemini"


class ToolExecution(BaseModel):

    tool_name: str

    arguments: dict[str, Any]

    result: Any


class AgentResponse(BaseModel):

    message: str

    answer: str

    provider: str

    iterations: int

    tool_executions: list[ToolExecution]