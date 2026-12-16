from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_schedule_workflow():
    response = client.post(
        "/api/v1/workflows/schedule",
        json={
            "workflow_name": "nightly_sync",
            "cron_expression": "0 0 * * *",
            "organization_id": 1
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["workflow_name"] == "nightly_sync"
    assert data["status"] == "scheduled"
    assert "schedule_id" in data

def test_handle_webhook():
    response = client.post(
        "/api/v1/workflows/webhooks",
        json={
            "event_type": "document.indexed",
            "payload": {"document_id": 42}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["processed"] is True
