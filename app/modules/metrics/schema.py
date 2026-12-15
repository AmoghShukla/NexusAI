from pydantic import BaseModel, Field, ConfigDict

class SystemMetrics(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    active_connections: int = Field(default=1)
    memory_usage_mb: float = Field(default=45.2)
    cpu_utilization_pct: float = Field(default=12.4)

class MetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str = Field(default="ok")
    uptime_seconds: int = Field(default=3600)
    system: SystemMetrics
