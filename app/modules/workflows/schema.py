from datetime import datetime, UTC
from pydantic import BaseModel, Field, ConfigDict

class WorkflowScheduleRequest(BaseModel):
    workflow_name: str = Field(min_length=1, max_length=150)
    organization_id: int = Field(gt=0)
    cron_schedule: str = Field(min_length=5, max_length=100)
    idempotency_key: str = Field(min_length=1, max_length=100)

class WorkflowScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    workflow_id: str
    workflow_name: str
    organization_id: int
    cron_schedule: str
    idempotency_key: str
    status: str
    created_at: datetime

class WebhookEventRequest(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict
    signature: str = Field(min_length=1, max_length=200)

class WebhookEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_id: str
    status: str
    processed: bool
    processed_at: datetime
