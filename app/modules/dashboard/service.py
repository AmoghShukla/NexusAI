from app.modules.dashboard.schema import DashboardStatsResponse

class DashboardService:
    def __init__(self) -> None:
        pass

    def get_stats(self) -> DashboardStatsResponse:
        return DashboardStatsResponse(
            total_organizations=15,
            active_workflows=52,
            documents_indexed=345,
            system_status="operational"
        )
