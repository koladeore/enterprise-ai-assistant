import json
import logging

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)

from enterprise_ai_assistant.providers.factory import (
    get_chat_model
)

from enterprise_ai_assistant.tools.expense_tools import (
    calculate_expense_total,
    check_expense_approval
)

from enterprise_ai_assistant.schemas.agent import (
    AgentRequest,
    AgentResponse,
    ToolExecution
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError
)


logger = logging.getLogger(__name__)


class AgentService:

    MAX_ITERATIONS = 5

    MAX_TOOL_CALLS = 10

    def __init__(self):

        self.tools = [
            calculate_expense_total,
            check_expense_approval
        ]

        self.tool_map = {
            tool.name: tool
            for tool in self.tools
        }

    async def run(
        self,
        request: AgentRequest
    ) -> AgentResponse:

        model = get_chat_model(request.provider)

        model_with_tools = model.bind_tools(
            self.tools
        )

        messages = [
            SystemMessage(
                content=(
                    "You are an enterprise AI assistant. "
                    "Use available tools when necessary. "
                    "Use tools for expense calculations "
                    "and approval decisions. "
                    "Do not invent tool results. "
                    "Do not claim to submit or approve expenses. "
                    "Ask for missing information when necessary."
                )
            ),
            HumanMessage(
                content=request.message
            )
        ]

        tool_executions = []

        try:

            for iteration in range(
                1,
                self.MAX_ITERATIONS + 1
            ):

                response = await model_with_tools.ainvoke(
                    messages
                )

                messages.append(response)

                if response.invalid_tool_calls:

                    raise AIProviderError(
                        "Model generated invalid tool calls"
                    )

                if not response.tool_calls:

                    return AgentResponse(
                        message=request.message,
                        answer=response.text,
                        provider=request.provider,
                        iterations=iteration,
                        tool_executions=tool_executions
                    )

                if (
                    len(tool_executions)
                    + len(response.tool_calls)
                    > self.MAX_TOOL_CALLS
                ):

                    raise AIProviderError(
                        "Agent exceeded maximum tool calls"
                    )

                for tool_call in response.tool_calls:

                    tool_name = tool_call["name"]

                    arguments = tool_call["args"]

                    selected_tool = self.tool_map.get(
                        tool_name
                    )

                    if selected_tool is None:

                        result = {
                            "error": "Unknown tool"
                        }

                    else:

                        try:

                            result = await selected_tool.ainvoke(
                                arguments
                            )

                        except Exception:

                            logger.exception(
                                "Tool execution failed: %s",
                                tool_name
                            )

                            result = {
                                "error": "Tool execution failed"
                            }

                    tool_executions.append(
                        ToolExecution(
                            tool_name=tool_name,
                            arguments=arguments,
                            result=result
                        )
                    )

                    messages.append(
                        ToolMessage(
                            content=json.dumps(result),
                            tool_call_id=tool_call["id"]
                        )
                    )

            raise AIProviderError(
                "Agent exceeded maximum iterations"
            )

        except AIProviderError:

            raise

        except Exception as error:

            logger.exception("Agent execution failed")

            raise AIProviderError(
                "Failed to execute AI agent"
            ) from error