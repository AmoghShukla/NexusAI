from pydantic import BaseModel, Field, ConfigDict

class WorkflowScheduleRequest(BaseModel):
    workflow_name: str = Field(min_length=1, max_length=255)
    cron_expression: str = Field(min_length=1, max_length=100)
    organization_id: int = Field(gt=0)

class WorkflowScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    schedule_id: str
    workflow_id: str
    workflow_name: str
    cron_expression: str
    status: str

class WorkflowWebhookRequest(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict

class WorkflowWebhookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    processed: bool
    event_type: str
