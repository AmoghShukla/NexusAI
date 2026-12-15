from pydantic import BaseModel, Field, ConfigDict

class AgentRunRequest(BaseModel):
    task: str = Field(min_length=1, max_length=2000)
    organization_id: int = Field(gt=0)
    max_steps: int = Field(default=5, ge=1, le=20)

class AgentToolCall(BaseModel):
    tool_name: str
    arguments: dict
    result: str

class AgentRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    run_id: str
    task: str
    status: str
    steps_executed: int
    tool_calls: list[AgentToolCall]
    final_output: str

class CheckpointResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    run_id: str
    task: str
    state: str
    memory: dict
