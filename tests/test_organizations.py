from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.main import app
from app.modules.auth.models import Base
from app.modules.organizations.router import get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)

def test_create_organization(monkeypatch):
    payload = {"name": "Acme Corp", "slug": "acme-corp"}
    assert client.post("/api/v1/organizations/", json=payload).status_code == 401
    credentials = {"email": "owner@example.com", "password": "securepassword123"}
    assert client.post("/api/v1/auth/register", json=credentials).status_code == 201
    login = client.post("/api/v1/auth/token", json=credentials)
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    response = client.post("/api/v1/organizations/", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Acme Corp"
    assert data["slug"] == "acme-corp"
    assert data["is_active"] is True

    documents = {"query": "workflow", "organization_id": data["id"]}
    assert client.post("/api/v1/documents/search", json=documents, headers=headers).status_code == 200

    # Simulate a pre-insert lookup that missed a concurrent insertion.
    from app.modules.organizations.repository import OrganizationRepository

    get_by_slug = OrganizationRepository.get_by_slug
    lookup_results = iter((None,))

    def read_slug(repository, slug):
        try:
            return next(lookup_results)
        except StopIteration:
            return get_by_slug(repository, slug)

    monkeypatch.setattr(OrganizationRepository, "get_by_slug", read_slug)
    duplicate = client.post("/api/v1/organizations/", json=payload, headers=headers)
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "Organization with this slug already exists"
    assert client.post("/api/v1/documents/search", json=documents, headers=headers).status_code == 200
