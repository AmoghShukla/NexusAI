from datetime import datetime, UTC
from app.modules.health.schema import HealthResponse

class HealthService:
    def get_health_status(self) -> HealthResponse:
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(UTC)
        )
