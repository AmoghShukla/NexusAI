import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.modules.auth.models import Base, UserModel
from app.modules.auth.router import get_db
from app.modules.organizations.models import OrganizationMemberModel, OrganizationModel
from app.main import app

client = TestClient(app)

@pytest.fixture
def member_headers():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)

    def session_override():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = session_override
    try:
        credentials = {"email": "documents@example.com", "password": "securepassword123"}
        assert client.post("/api/v1/auth/register", json=credentials).status_code == 201
        with sessions.begin() as session:
            user = session.query(UserModel).filter_by(email=credentials["email"]).one()
            session.add_all([
                OrganizationModel(id=1, name="Member Org", slug="member-org", is_active=True),
                OrganizationModel(id=2, name="Other Org", slug="other-org", is_active=True),
                OrganizationModel(id=3, name="Inactive Org", slug="inactive-org", is_active=False),
            ])
            session.flush()
            session.add_all([
                OrganizationMemberModel(organization_id=1, user_id=user.id, role="member"),
                OrganizationMemberModel(organization_id=3, user_id=user.id, role="member"),
            ])
        login = client.post("/api/v1/auth/token", json=credentials)
        assert login.status_code == 200
        yield {"Authorization": f"Bearer {login.json()['access_token']}"}
    finally:
        del app.dependency_overrides[get_db]
        engine.dispose()


def test_document_ingestion_and_search(member_headers):
    upload_payload = {
        "filename": "enterprise_guide.pdf",
        "content": "NexusAI provides enterprise agentic workflows and robust document ingestion with vector search capabilities.",
        "organization_id": 1
    }
    response = client.post("/api/v1/documents/upload", json=upload_payload, headers=member_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "enterprise_guide.pdf"
    assert data["organization_id"] == 1
    assert data["status"] == "indexed"
    document = client.get(f"/api/v1/documents/organizations/1/{data['id']}", headers=member_headers)
    assert document.status_code == 200
    assert document.headers["Cache-Control"] == "no-store"
    assert document.json() == {"id": data["id"], **upload_payload}


    search_payload = {
        "query": "agentic workflows",
        "organization_id": 1,
        "limit": 5
    }
    response = client.post("/api/v1/documents/search", json=search_payload, headers=member_headers)
    assert response.status_code == 200
    search_data = response.json()
    assert response.headers["Cache-Control"] == "no-store"
    assert search_data["query"] == "agentic workflows"
    assert len(search_data["results"]) > 0
    assert search_data["results"][0]["id"] == data["id"]
    assert "agentic workflows" in search_data["results"][0]["snippet"]

    search_payload["query"] = "unmatched text"
    empty = client.post("/api/v1/documents/search", json=search_payload, headers=member_headers)
    assert empty.status_code == 200
    assert empty.json()["results"] == []


def test_search_requires_organization_membership(member_headers):
    payload = {"query": "documents", "organization_id": 2}
    assert client.post("/api/v1/documents/search", json=payload).status_code == 401
    response = client.post("/api/v1/documents/search", json=payload, headers=member_headers)
    assert response.status_code == 403


def test_document_search_excludes_matches_from_other_organizations(member_headers):
    credentials = {"email": "other@example.com", "password": "securepassword123"}
    assert client.post("/api/v1/auth/register", json=credentials).status_code == 201
    login = client.post("/api/v1/auth/token", json=credentials)
    assert login.status_code == 200
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    organization = client.post(
        "/api/v1/organizations/",
        json={"name": "Private Org", "slug": "private-org"},
        headers=other_headers,
    )
    assert organization.status_code == 201
    upload = client.post(
        "/api/v1/documents/upload",
        json={"filename": "private.txt", "content": "shared keyword", "organization_id": organization.json()["id"]},
        headers=other_headers,
    )
    assert upload.status_code == 201

    own_search = client.post(
        "/api/v1/documents/search",
        json={"query": "shared keyword", "organization_id": organization.json()["id"]},
        headers=other_headers,
    )
    assert own_search.status_code == 200
    assert [result["id"] for result in own_search.json()["results"]] == [upload.json()["id"]]

    denied_upload = client.post(
        "/api/v1/documents/upload",
        json={"filename": "blocked.txt", "content": "shared keyword", "organization_id": 1},
        headers=other_headers,
    )
    assert denied_upload.status_code == 403
    document_id = upload.json()["id"]
    assert client.get(f"/api/v1/documents/organizations/1/{document_id}", headers=member_headers).status_code == 404
    private_path = f"/api/v1/documents/organizations/{organization.json()['id']}/{document_id}"
    assert client.get(private_path, headers=member_headers).status_code == 403

    search = client.post(
        "/api/v1/documents/search",
        json={"query": "shared keyword", "organization_id": 1},
        headers=member_headers,
    )
    assert search.status_code == 200
    assert search.json()["results"] == []


@pytest.mark.parametrize("field", ["filename", "content"])
def test_document_upload_rejects_blank_fields(member_headers, field):
    payload = {"filename": "document.txt", "content": "Useful content", "organization_id": 1}
    payload[field] = " \t\n"
    response = client.post("/api/v1/documents/upload", json=payload, headers=member_headers)
    assert response.status_code == 422
    assert any(error["loc"] == ["body", field] for error in response.json()["detail"])


def test_document_search_treats_percent_as_literal(member_headers):
    payload = {"filename": "budget.txt", "content": "Allocation is 50 percent", "organization_id": 1}
    assert client.post("/api/v1/documents/upload", json=payload, headers=member_headers).status_code == 201
    response = client.post(
        "/api/v1/documents/search",
        json={"query": "50%", "organization_id": 1},
        headers=member_headers,
    )
    assert response.status_code == 200
    assert response.json()["results"] == []


@pytest.mark.parametrize(("route", "payload", "field"), [
    ("upload", {"filename": "a\x00.txt", "content": "Useful text"}, "filename"),
    ("upload", {"filename": "a.txt", "content": "Useful\x00 text"}, "content"),
    ("search", {"query": "Useful\x00"}, "query"),
])
def test_document_requests_reject_null_characters(member_headers, route, payload, field):
    response = client.post(
        f"/api/v1/documents/{route}",
        json={**payload, "organization_id": 1},
        headers=member_headers,
    )
    assert response.status_code == 422
    assert any(error["loc"] == ["body", field] for error in response.json()["detail"])


def test_inactive_organization_denies_document_access(member_headers):
    upload = {"filename": "guide.txt", "content": "workflow", "organization_id": 3}
    search = {"query": "workflow", "organization_id": 3}
    assert client.post("/api/v1/documents/upload", json=upload, headers=member_headers).status_code == 403
    assert client.post("/api/v1/documents/search", json=search, headers=member_headers).status_code == 403
    assert client.get("/api/v1/documents/organizations/3/1", headers=member_headers).status_code == 403
