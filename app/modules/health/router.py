from datetime import datetime, UTC
from fastapi import APIRouter, Depends
from app.modules.health.schema import HealthResponse
from app.modules.health.service import HealthService

router = APIRouter(tags=["health"])

def get_health_service() -> HealthService:
    return HealthService()

@router.get("/health", response_model=HealthResponse)
async def health_check(service: HealthService = Depends(get_health_service)) -> HealthResponse:
    return service.get_health_status()
