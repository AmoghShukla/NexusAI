from datetime import datetime, UTC
from fastapi import APIRouter
from app.modules.health.schema import HealthResponse

router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(UTC)
    )
