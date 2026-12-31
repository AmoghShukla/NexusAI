import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_get_dashboard_stats() -> None:
    response = client.get("/api/v1/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert data["system_status"] == "operational"
    assert data["total_organizations"] == 15
    assert data["active_workflows"] == 52
