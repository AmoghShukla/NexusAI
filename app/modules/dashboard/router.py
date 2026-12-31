from fastapi import APIRouter, Depends, status
from app.modules.dashboard.schema import DashboardStatsResponse
from app.modules.dashboard.service import DashboardService

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

def get_dashboard_service() -> DashboardService:
    return DashboardService()

@router.get("", response_model=DashboardStatsResponse, status_code=status.HTTP_200_OK)
async def get_dashboard_stats(
    service: DashboardService = Depends(get_dashboard_service)
) -> DashboardStatsResponse:
    return service.get_stats()
