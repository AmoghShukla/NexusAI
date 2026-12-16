from datetime import datetime, UTC
from pydantic import BaseModel, Field, ConfigDict

class WorkflowScheduleRequest(BaseModel):
    workflow_name: str = Field(min_length=1, max_length=100)
    cron_expression: str = Field(min_length=5, max_length=100)
    organization_id: int = Field(gt=0)

class WorkflowScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    schedule_id: str
    workflow_name: str
    cron_expression: str
    status: str
    next_run_at: datetime

class WebhookEventRequest(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict = Field(default_factory=dict)

class WebhookEventResponse(BaseModel):
    status: str
    received_at: datetime
    processed: bool
