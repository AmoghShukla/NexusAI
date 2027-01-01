from fastapi import APIRouter, Depends, status
from app.modules.workflows.schema import (
    WorkflowScheduleRequest,
    WorkflowScheduleResponse,
    WorkflowWebhookRequest,
    WorkflowWebhookResponse,
)
from app.modules.workflows.service import WorkflowService

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])

def get_workflow_service() -> WorkflowService:
    return WorkflowService()

@router.post("/schedule", response_model=WorkflowScheduleResponse, status_code=status.HTTP_201_CREATED)
async def schedule_workflow(
    payload: WorkflowScheduleRequest,
    service: WorkflowService = Depends(get_workflow_service)
) -> WorkflowScheduleResponse:
    return service.schedule_workflow(payload)

@router.post("/webhooks", response_model=WorkflowWebhookResponse, status_code=status.HTTP_200_OK)
async def handle_webhook(
    payload: WorkflowWebhookRequest,
    service: WorkflowService = Depends(get_workflow_service)
) -> WorkflowWebhookResponse:
    return service.handle_webhook(payload)

@router.get("/health", response_model=dict, status_code=status.HTTP_200_OK)
async def workflow_health() -> dict:
    return {"status": "healthy", "module": "workflows"}
