from pydantic import BaseModel, Field, ConfigDict

class DashboardStatsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_organizations: int = Field(default=12)
    active_workflows: int = Field(default=48)
    documents_indexed: int = Field(default=320)
    system_status: str = Field(default="operational")
