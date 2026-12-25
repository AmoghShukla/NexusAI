from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import jwt
import pytest

from app.main import app
from app.modules.auth.models import Base, UserModel
from app.modules.auth.router import get_current_user, get_db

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
    yield TestingSessionLocal
    del app.dependency_overrides[get_db]
    Base.metadata.drop_all(bind=engine)

def test_register_and_login(monkeypatch):
    signing_key = "test-signing-key-for-login-integration"
    monkeypatch.setenv("NEXUSAI_JWT_SIGNING_KEY", signing_key)
    payload = {"email": "test@example.com", "password": "securepassword123"}
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["is_active"] is True

    # Duplicate registration
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400

    # Login token
    response = client.post("/api/v1/auth/token", json=payload)
    assert response.status_code == 200
    token_data = response.json()
    claims = jwt.decode(token_data["access_token"], signing_key, algorithms=["HS256"])
    assert claims["sub"] == payload["email"]
    assert "exp" in claims
    assert token_data["token_type"] == "bearer"

def test_inactive_account_cannot_receive_token(setup_db):
    payload = {"email": "inactive@example.com", "password": "securepassword123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201

    with setup_db() as session:
        user = session.query(UserModel).filter_by(email=payload["email"]).one()
        user.is_active = False
        session.commit()

    response = client.post("/api/v1/auth/token", json=payload)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert "access_token" not in response.json()

def test_current_user_rejects_token_after_deactivation(setup_db):
    payload = {"email": "member@example.com", "password": "securepassword123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    login = client.post("/api/v1/auth/token", json=payload)
    assert login.status_code == 200
    assert login.headers["Cache-Control"] == "no-store"
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials=login.json()["access_token"]
    )

    with setup_db() as session:
        user = get_current_user(credentials, session)
        assert user.email == payload["email"]
        user.is_active = False
        session.commit()

    with setup_db() as session, pytest.raises(HTTPException) as error:
        get_current_user(credentials, session)
    assert error.value.status_code == 401

def test_profile_requires_bearer_token_and_returns_public_fields():
    profile_path = "/api/v1/auth/me"
    missing = client.get(profile_path)
    assert missing.status_code == 401
    assert missing.headers["WWW-Authenticate"] == "Bearer"

    payload = {"email": "profile@example.com", "password": "securepassword123"}
    registration = client.post("/api/v1/auth/register", json=payload)
    assert registration.status_code == 201
    login = client.post("/api/v1/auth/token", json=payload)
    assert login.status_code == 200
    assert login.headers["Cache-Control"] == "no-store"
    access_token = login.json()["access_token"]
    profile = client.get(profile_path, headers={"Authorization": f"Bearer {access_token}"})
    assert profile.status_code == 200
    assert profile.headers["Cache-Control"] == "no-store"
    assert profile.json() == registration.json()
