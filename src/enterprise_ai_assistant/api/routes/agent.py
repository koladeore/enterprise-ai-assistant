from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from enterprise_ai_assistant.models.user import User

from enterprise_ai_assistant.api.dependencies.auth import (
    get_current_user
)

from enterprise_ai_assistant.schemas.agent import (
    AgentRequest,
    AgentResponse
)

from enterprise_ai_assistant.services.agent_service import (
    AgentService
)

from enterprise_ai_assistant.core.exceptions import (
    AIProviderError
)


router = APIRouter(prefix="/agent")


@router.post(
    "/run",
    response_model=AgentResponse
)
async def run_agent(
    request: AgentRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
):

    service = AgentService()

    try:

        return await service.run(request)

    except AIProviderError as error:

        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error