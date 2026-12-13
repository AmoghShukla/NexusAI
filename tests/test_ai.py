from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_groq_completion():
    payload = {"prompt": "Hello NexusAI", "temperature": 0.5}
    response = client.post("/api/v1/ai/completions", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "Mocked Groq response" in data["content"]
    assert data["model"] == "llama-3.3-70b-versatile"
    assert data["usage_tokens"] > 0
