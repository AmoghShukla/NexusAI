from fastapi import APIRouter, Depends, status
from app.modules.metrics.schema import MetricsResponse
from app.modules.metrics.service import MetricsService

router = APIRouter(prefix="/api/v1/metrics", tags=["metrics"])

def get_metrics_service() -> MetricsService:
    return MetricsService()

@router.get("", response_model=MetricsResponse, status_code=status.HTTP_200_OK)
async def get_metrics(
    service: MetricsService = Depends(get_metrics_service)
) -> MetricsResponse:
    return service.collect_metrics()
