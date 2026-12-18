from app.modules.health.service import HealthService

def test_health_service_returns_healthy():
    service = HealthService()
    response = service.get_health_status()
    assert response.status == "healthy"
    assert response.timestamp is not None
