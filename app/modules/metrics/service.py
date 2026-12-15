from app.modules.metrics.schema import MetricsResponse, SystemMetrics

class MetricsService:
    def __init__(self) -> None:
        pass

    def collect_metrics(self) -> MetricsResponse:
        return MetricsResponse(
            status="healthy",
            uptime_seconds=7200,
            system=SystemMetrics(
                active_connections=4,
                memory_usage_mb=58.6,
                cpu_utilization_pct=14.2
            )
        )
