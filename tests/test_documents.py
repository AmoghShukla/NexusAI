from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_document_ingestion_and_search():
    upload_payload = {
        "filename": "enterprise_guide.pdf",
        "content": "NexusAI provides enterprise agentic workflows and robust document ingestion with vector search capabilities.",
        "organization_id": 1
    }
    response = client.post("/api/v1/documents/upload", json=upload_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "enterprise_guide.pdf"
    assert data["organization_id"] == 1
    assert data["status"] == "indexed"

    search_payload = {
        "query": "agentic workflows",
        "organization_id": 1,
        "limit": 5
    }
    response = client.post("/api/v1/documents/search", json=search_payload)
    assert response.status_code == 200
    search_data = response.json()
    assert search_data["query"] == "agentic workflows"
    assert len(search_data["results"]) > 0
    assert "agentic workflows" in search_data["results"][0]["snippet"]
