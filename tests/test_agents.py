from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_agent_run_and_checkpoint():
    run_payload = {
        "task": "Analyze quarterly financial report and summarize risks",
        "organization_id": 1,
        "max_steps": 3
    }
    response = client.post("/api/v1/agents/run", json=run_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["steps_executed"] > 0
    assert len(data["tool_calls"]) > 0
    assert "run_id" in data

    run_id = data["run_id"]
    chk_response = client.get(f"/api/v1/agents/checkpoints/{run_id}")
    assert chk_response.status_code == 200
    chk_data = chk_response.json()
    assert chk_data["run_id"] == run_id
    assert chk_data["state"] == "paused_for_approval"
    assert "memory" in chk_data
