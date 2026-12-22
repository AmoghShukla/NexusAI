from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_application_uses_settings():
    from app.core.config import Settings
    from app.main import create_app

    application = create_app(Settings(app_name="NexusAI-Test", debug=True))
    with TestClient(application) as test_client:
        schema = test_client.get("/openapi.json")
        assert schema.status_code == 200
        assert schema.json()["info"]["title"] == "NexusAI-Test"
        assert application.debug is True
        assert test_client.get("/health").status_code == 200


def test_application_instances_are_isolated():
    from app.core.config import Settings
    from app.main import create_app

    first = create_app(Settings(app_name="First", debug=True))
    second = create_app(Settings(app_name="Second", debug=False))
    assert first.title == "First"
    assert first.debug is True
    assert second.title == "Second"
    assert second.debug is False
