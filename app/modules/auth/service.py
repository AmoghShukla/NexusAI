from datetime import datetime, timedelta, UTC
import os
import secrets

import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schema import UserCreate, UserResponse, TokenResponse
from app.modules.auth.models import UserModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
DEV_SIGNING_KEY = secrets.token_urlsafe(48)


def get_signing_key() -> str:
    configured_key = os.getenv("NEXUSAI_JWT_SIGNING_KEY")
    if configured_key:
        if len(configured_key.encode("utf-8")) < 32:
            raise RuntimeError("NEXUSAI_JWT_SIGNING_KEY must be at least 32 bytes")
        return configured_key
    if settings.environment.casefold() in {"development", "test"}:
        return DEV_SIGNING_KEY
    raise RuntimeError("NEXUSAI_JWT_SIGNING_KEY is required outside development and test")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthService:
    def __init__(self, session: Session) -> None:
        self.repository = AuthRepository(session)

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    def register_user(self, user_in: UserCreate) -> UserResponse:
        existing = self.repository.get_by_email(user_in.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        hashed = self.hash_password(user_in.password)
        user = self.repository.create(user_in, hashed)
        return UserResponse.model_validate(user)

    def authenticate_user(self, user_in: UserCreate) -> TokenResponse:
        user = self.repository.get_by_email(user_in.email)
        if not user or not self.verify_password(user_in.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode = {"sub": user.email, "exp": expire}
        encoded_jwt = jwt.encode(to_encode, get_signing_key(), algorithm=ALGORITHM)
        return TokenResponse(access_token=encoded_jwt)
