from fastapi import APIRouter, Depends, status
from app.modules.agents.schema import AgentRunRequest, AgentRunResponse, CheckpointResponse
from app.modules.agents.service import AgentService

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])

def get_agent_service() -> AgentService:
    return AgentService()

@router.post("/run", response_model=AgentRunResponse, status_code=status.HTTP_200_OK)
async def run_agent(
    payload: AgentRunRequest,
    service: AgentService = Depends(get_agent_service)
) -> AgentRunResponse:
    return service.execute_agent(payload)

@router.get("/checkpoints/{run_id}", response_model=CheckpointResponse, status_code=status.HTTP_200_OK)
async def get_checkpoint(
    run_id: str,
    service: AgentService = Depends(get_agent_service)
) -> CheckpointResponse:
    return service.get_checkpoint(run_id)
